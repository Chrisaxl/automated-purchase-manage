"""Suíte local. Não envia requisições nem altera a base da instalação."""
from pathlib import Path
if (Path(__file__).resolve().parents[1]/'config.json').exists():
    raise RuntimeError('Execute python tests/verificar.py para isolar a configuração')
from gestor import *
from estados import *
from unittest.mock import patch
from contextlib import chdir
from tempfile import TemporaryDirectory
from painel import registrar,link_produto
from validacao import compat,gtin,pagamento,offer
import unittest,gestor
def pedido(id='A',q=10):
    return [id,agora(),'Item QA 50ml azul','QA','AB123','1234',None,q,'Teste','Normal',None,None,None,'Aberto']
def compra(q,id='A',num='1'):
    return ['C'+num,pedido()[2],'QA','AB123','1234',q,'Fornecedor 03',agora(),10,num,'Teste','Aguardando',id,None]
def card(site='Fornecedor 03'):
    return dict(name='Item QA 50ml azul AB123',brand='QA',code='1',url='https://www.'+sites[site]+'/teste',text='REF. 1234',price='R$ 3,00',pack='UNIDADE',min=1,max='100')
def sim(jobs):return {key:dict(sign=True,cards=[card(key[1])]) for key in jobs}
def nenhum(jobs):return {k:{'error':'Sem resultados'} for k in jobs}
class QA(unittest.TestCase):
    def setUp(self):
        self.w=new()
        self.p,self.s,self.c,self.h,self.d,_,self.log,self.r=self.w.worksheets
        row(self.p,5,pedido())
    def runqa(self,fn=sim):atualizar(self.w,'manual',fn)
    def fechar(self):
        self.p['N5']='COMPRADO'
        self.runqa(lambda _:self.fail('consulta indevida'))
    def parcial(self):
        row(self.h,5,compra(6))
        self.runqa()
    def test_01_comprado_fora_dos_ativos(self):
        self.runqa()
        self.fechar()
        self.assertFalse(conciliar(self.w,agora()))
        self.assertTrue(self.p.row_dimensions[5].hidden)
        self.assertFalse(list(records(self.s)) or list(records(self.c)))
    def test_02_preserva_historico(self):
        self.parcial()
        self.fechar()
        self.assertEqual([a[5] for _,a in records(self.h)],[6,4])
        self.assertEqual(self.h['J5'].value,'1')
        self.assertIsNone(self.h['I6'].value)
    def test_03_sem_nova_pesquisa(self):
        self.fechar()
        for dia in ['segunda','quarta','sexta','relatorio']:atualizar(self.w,dia,lambda _:self.fail())
    def test_04_sem_pendencia(self):
        self.runqa(nenhum)
        self.p['K5']='Comprado'
        atualizar(self.w,'relatorio')
        self.assertFalse(list(records(self.d)))
    def test_05_parcial(self):
        self.parcial()
        self.assertEqual([self.p[x+'5'].value for x in ['H','Q','R','K']],[10,6,4,'COMPRA PARCIAL'])
        self.assertEqual(self.s['I5'].value,4)
        self.assertEqual(self.c['F5'].value,4)
        self.assertEqual(self.r['M5'].value,1)
        self.assertEqual(self.r['I5'].value,12)
        self.runqa(nenhum)
        self.assertEqual(self.d['D5'].value,4)
    def test_06_excesso_negativo_zero(self):
        for q in [11,0,-1,1.5]:
            row(self.h,5,compra(q))
            with self.assertRaises(ValueError):self.runqa()
    def test_07_cancelado_fora_dos_ativos(self):
        self.runqa()
        self.p['N5']='CANCELADO'
        self.runqa(lambda _:self.fail())
        self.assertFalse(list(records(self.s)) or list(records(self.c)) or list(records(self.d)))
        self.assertTrue(self.p.row_dimensions[5].hidden)
    def test_08_cancelado_preservado(self):
        self.parcial()
        self.p['N5']='Cancelado'
        conciliar(self.w,agora(),'Teste')
        self.assertEqual(self.h['F5'].value,6)
        self.assertEqual(self.p['T5'].value,'Teste')
        self.assertIsNotNone(self.p['S5'].value)
        self.assertEqual(self.p['K5'].value,'CANCELADO')
    def test_09_relatorio(self):
        self.parcial()
        for i,dec in enumerate(['Comprado','Cancelado'],6):
            row(self.p,i,pedido(str(i)))
            self.p.cell(i,14).value=dec
        atualizar(self.w,'relatorio',lambda _:self.fail())
        self.assertEqual([self.r[x+'5'].value for x in ['L','M','N','O','P']],[1,1,1,0,1])
    def test_10_integridade_roundtrip(self):
        self.parcial()
        self.fechar()
        b=BytesIO()
        self.w.save(b)
        w=load_workbook(b)
        self.assertEqual([a[5] for _,a in records(w.worksheets[3])],[6,4])
        self.assertEqual(w.worksheets[0]['H5'].value,10)
        self.assertEqual(w.worksheets[0]['C5'].value,pedido()[2])
    def test_11_nao_duplica(self):
        self.fechar()
        self.fechar()
        self.assertEqual(len(list(records(self.h))),1)
        w=new()
        row(w.worksheets[0],5,pedido())
        for i in (5,6):
            row(w.worksheets[3],i,compra(2))
            w.worksheets[3].cell(i,1).value=str(i)
        with self.assertRaisesRegex(ValueError,'já registrada'):conciliar(w,agora())
    def test_12_zero_sem_confirmacao(self):
        row(self.h,5,compra(10))
        self.runqa(lambda _:self.fail())
        self.assertNotEqual(self.p['K5'].value,'COMPRADO')
        self.assertEqual(self.p['N5'].value,'Aberto')
        self.assertEqual(self.r['O5'].value,1)
        self.fechar()
        self.assertEqual(len(list(records(self.h))),1)
    def test_13_identificadores(self):
        self.assertTrue(gtin('2000000000015'))
        self.assertFalse(gtin('2000000000016'))
        p=pedido()
        p[6]='2000000000015'
        c=card()
        c['ean']='2000000000016'
        self.assertEqual(compat(p,c),'INCOMPATÍVEL')
        c['ean']=p[6]
        c['ref']='1234'
        self.assertEqual(compat(p,c),'EXATO')
    def test_14_sem_marca_codigo(self):
        for x in 'DEF':self.p[x+'5'].value=None
        self.runqa()
        self.assertEqual(self.s['L5'].value,'PROVÁVEL')
    def test_15_tipo_quantidade(self):
        for q in [0,-2,'10',None,1.5]:
            self.p['H5']=q
            self.runqa(lambda _:self.fail())
            self.assertEqual(self.p['K5'].value,'PENDENTE')
    def test_16_internet(self):
        def falhar(jobs):raise ConnectionError()
        self.runqa(falhar)
        self.assertEqual(self.p['K5'].value,'PENDENTE')
        self.assertEqual(self.log['H5'].value,'Consulta sem resposta')
    def test_17_site_e_sessao(self):
        def falha(jobs):
            r=sim(jobs)
            for k in jobs:
                if k[1]=='Fornecedor 03':r[k]={'error':'Site indisponível'}
                if k[1]=='Fornecedor 02':r[k]['sign']=False
            return r
        self.runqa(falha)
        self.assertEqual(self.s['D5'].value,'Fornecedor 01')
        self.assertEqual(self.log['H6'].value,'Sessão não confirmada')
    def test_18_sem_resultados(self):
        self.runqa(nenhum)
        self.assertEqual(self.p['K5'].value,'INDISPONÍVEL')
        self.assertEqual(self.r['D5'].value,1)
    def test_19_sem_preco(self):
        def falta(jobs):
            r=sim(jobs)
            for v in r.values():v['cards'][0]['price']=''
            return r
        self.runqa(falta)
        self.assertFalse(list(records(self.s)))
        self.assertEqual(self.p['K5'].value,'ENCONTRADO')
    def test_20_gravacao_falha(self):
        with TemporaryDirectory() as t,chdir(t):
            save(self.w,FILE,None)
            old=FILE.read_bytes()
            with patch('os.replace',side_effect=PermissionError()):
                with self.assertRaises(PermissionError):save(self.w,FILE,old)
            self.assertEqual(FILE.read_bytes(),old)
    def test_21_mudanca_durante_busca(self):
        with TemporaryDirectory() as t,chdir(t):
            save(self.w,FILE,None)
            old=FILE.read_bytes()
            def muda(jobs):
                outro=load_workbook(FILE)
                outro.worksheets[0]['N5']='Cancelado'
                outro.save(FILE)
                return sim(jobs)
            self.runqa(muda)
            with self.assertRaises(PermissionError):save(self.w,FILE,old)
            self.assertEqual(load_workbook(FILE).worksheets[0]['N5'].value,'Cancelado')
    def test_22_ausente_interrupcao(self):
        with TemporaryDirectory() as t,chdir(t),patch.object(gestor,'ROOT',Path(t)):
            self.assertEqual(executar('manual'),1)
            save(self.w,FILE,None)
            old=FILE.read_bytes()
            with patch.object(gestor,'atualizar',side_effect=InterruptedError()):self.assertEqual(executar('manual'),3)
            self.assertEqual(FILE.read_bytes(),old)
            self.assertEqual(executar('relatorio'),0)
    def test_23_links_e_formulas(self):
        self.runqa()
        self.assertIsNone(link_produto(self.s,5))
        self.s['M5'].hyperlink=self.s['M5'].value
        self.assertIsNotNone(link_produto(self.s,5))
        self.s['M5'].hyperlink='https://example.org/checkout'
        self.assertIsNone(link_produto(self.s,5))
        self.p['C5']='=1+1'
        with self.assertRaises(ValueError):self.runqa()
    def test_24_pagamento(self):
        self.assertEqual(pagamento('Boleto 3x de R$ 10,00 com juros')[2:], [10,'com juros'])
        self.assertFalse(pagamento('Cartão 3x')[0])
        self.assertFalse(pagamento('Boleto à vista')[0])
        self.assertIn('INDISPONÍVEL',pagamento('Boleto indisponível')[3])
    def test_25_sem_repetir_por_termo(self):
        row(self.p,6,pedido('B'))
        calls=[]
        self.runqa(lambda j:calls.extend(j) or sim(j))
        self.assertEqual(len(calls),5)
        self.assertFalse(list(records(self.s)))
    def test_26_painel(self):
        with TemporaryDirectory() as t,chdir(t):
            self.runqa()
            save(self.w,FILE,None)
            registrar(3,None,{1:pedido()[2],5:'6',6:'Fornecedor 03',7:'19/12/2026',8:'10',9:'001',10:'Teste',11:'Aguardando',12:'A'},FILE.read_bytes())
            w=load_workbook(FILE)
            self.assertEqual(w.worksheets[0]['R5'].value,4)
            self.assertEqual(w.worksheets[4]['D5'].value,4)
            self.assertFalse(list(records(w.worksheets[1])))
            registrar(0,5,{13:'Comprado'},FILE.read_bytes())
            w=load_workbook(FILE)
            self.assertTrue(w.worksheets[0].row_dimensions[5].hidden)
            self.assertEqual(w.worksheets[3]['F6'].value,4)
    def test_27_planilha(self):
        self.assertEqual(len(self.w.worksheets),8)
        self.assertTrue(self.s.protection.sheet)
        self.assertTrue(self.p.data_validations.count>=3)
        self.assertTrue(len(self.p.conditional_formatting))
        self.assertTrue(self.p.auto_filter.ref)
        self.runqa()
        self.assertEqual(self.s['J5'].value,'=ROUND(H5*I5+U5,2)')
        self.assertEqual(self.p['K5'].value,'AGUARDANDO COMPRA')
    def test_28_fechamento_bloqueado(self):
        self.fechar()
        self.p['N5']='Cancelado'
        with self.assertRaises(ValueError):self.runqa()
    def test_29_classificacao(self):
        a=pedido()
        a[5]=None
        self.assertNotEqual(offer(a,'Fornecedor 03',card())['grade'],'EXATO')
        self.assertNotEqual(offer(pedido(),'Fornecedor 03',{**card(),'name':'Item QA 100ml azul AB123'})['grade'],'EXATO')
        self.assertNotEqual(offer(pedido(),'Fornecedor 03',{**card(),'name':'Item QA 50ml verde AB123'})['grade'],'EXATO')
    def test_30_estrutura(self):
        self.p['C4']='Incorreto'
        with self.assertRaises(ValueError):self.runqa()
    def test_31_vinculo(self):
        row(self.h,5,compra(1,'DESCONHECIDO'))
        with self.assertRaises(ValueError):self.runqa()
    def test_32_falta_arquivo_vazio(self):
        w=new()
        atualizar(w,'segunda',lambda _:self.fail())
        self.assertFalse(list(records(w.worksheets[1])))
        self.assertEqual(w.worksheets[7]['P5'].value,0)
if __name__=='__main__':
    logging.basicConfig(filename='qa-simulacao.log',level=logging.INFO,encoding='utf8')
    unittest.main(verbosity=2)


