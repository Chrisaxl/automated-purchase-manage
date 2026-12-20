"""Somente dados sintéticos. Executar com python tests/verificar.py."""
from pathlib import Path
if (Path(__file__).resolve().parents[1]/'config.json').exists():
    raise RuntimeError('Execute python tests/verificar.py para isolar a configuração')
from gestor import *
from validacao import *
import gestor,tempfile,contextlib
from unittest.mock import patch
logging.basicConfig(filename='testes.log',level=logging.INFO,encoding='utf8')
p=[None,None,'Item TESTE 50ML verde','TESTE','AB123','1234',None,12,'TESTE','Normal',None,None,None,None,None,None]
def fake(jobs):
    return {key:dict(sign=True,cards=[dict(name='Item TESTE 50ML verde AB123',brand='TESTE',code='999',url='https://www.'+sites[s]+'/',text='REF. 1234\nBoleto 3x de R$ 8,00 sem juros',price='R$ 2,00' if s=='Fornecedor 03' else 'R$ 3,00',pack='UNIDADE',min=1,max='12')]) for key in jobs for q,s in [key[:2]]}
c=fake([('x','Fornecedor 03')])['x','Fornecedor 03']['cards'][0]
def teste(**kw):return offer(p,'Fornecedor 03',{**c,**kw})
print('TESTES SINTÉTICOS',agora())
w=new()
req,s,comp,h,d,_,log,r=w.worksheets
row(req,5,p)
atualizar(w,'manual',fake)
assert (s['D5'].value,s['T5'].value,r['I5'].value)==('Fornecedor 03',12,24)
assert s['J5'].value=='=ROUND(H5*I5+U5,2)' and s['P5'].value==8 and log.max_row==9
atualizar(w,'manual',fake)
assert (log.max_row,s.max_row)==(14,5)
print('OK comparação, relatório, parcelas, fórmula e reprocessamento')
row(h,5,['C1',p[2],'TESTE','AB123','1234',12,'Fornecedor 03',agora(),24,'N','TESTE','Aguardando'])
atualizar(w,'manual',fake)
assert 'Aguardando' in req['P5'].value and s.max_row==4
req['N5']='Repetição autorizada'
atualizar(w,'manual',fake)
assert s.max_row==5 and h['I5'].value==24
row(req,6,p)
atualizar(w,'manual',fake)
assert 'P-' in req['P6'].value and d.max_row==5
print('OK histórico, repetição autorizada, duplicidade aberta')
for attr,value in [('name','Item TESTE 500ML verde AB123'),('name','Item TESTE 50ML azul AB123'),('text','REF. 12345')]:
    assert teste(**{attr:value})['grade']=='INCOMPATÍVEL'
assert teste(text='')['grade']=='PROVÁVEL' and not gtin('12345678')
for attr,value in [('max','10'),('min',14),('price',''),('pack','CX/10'),('pack',''),('max','')]:
    assert not teste(**{attr:value})['ok']
assert teste(pack='CX/12',price='R$ 35,88')['unit']==Decimal('2.99')
assert not pagamento('PIX ou cartão 3x')[0] and not pagamento('Boleto à vista')[0]
assert 'INDISPONÍVEL' in pagamento('Boleto indisponível')[3] and pagamento('Boleto 3x')[2] is None
assert teste(text='REF. 1234\nFrete: R$ 4,90')['total']==Decimal('28.90')
print('OK compatibilidade, quantidade, embalagem, frete e pagamento')
def falha(jobs):
    res=fake(jobs)
    res[next(k for k in jobs if k[1]=='Fornecedor 03')]={'error':'Autenticação necessária'}
    return res
atualizar(w,'manual',falha)
assert s['D5'].value=='Fornecedor 01'
atualizar(w,'manual',lambda jobs:{j:{'error':'Tempo excedido'} for j in jobs})
assert d['I5'].value=='PENDENTE' and d['H5'].value.hour==10
req['H5']=-1
atualizar(w,'manual',fake)
assert 'quantidade' in d['E5'].value
print('OK falha isolada, pendência, próxima pesquisa e cadastro inválido')
with tempfile.TemporaryDirectory() as t,contextlib.chdir(t),patch.object(gestor,'ROOT',Path(t)):
    save(new(),FILE,None)
    old=FILE.read_bytes()
    marker=Path('~$'+FILE.name)
    marker.touch()
    print('Falha esperada no bloqueio simulado')
    assert executar('manual')==1 and FILE.read_bytes()==old
    marker.unlink()
    Path('em_execucao').write_text('TESTE')
    assert executar('relatorio')==0 and not Path('em_execucao').exists()
    assert next(Path('backups').iterdir()).read_bytes()==old
    assert load_workbook(next(Path('relatorios').iterdir())).sheetnames==names
    with open('.lock','a+b') as lock:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        assert executar('manual')==2
print('OK bloqueio, leitura, gravação, backup, relatório, interrupção e concorrência')
code=(__import__('configuracao').BASE/'src/extensao/gestor.mjs').read_text(encoding='utf8')
for op in ['.click(','.submit(','.requestSubmit(','.dispatchEvent(','chrome.cookies']:assert op not in code
assert len(sites)==5
try:offer(p,'Fornecedor 01',c)
except ValueError:pass
else:raise AssertionError()
print('OK revisão estática de ações e rejeição de domínio incorreto')


assert teste(name='Item TESTE 50 ML verde AB123')['grade']=='EXATO'
assert teste(brand='Outro')['grade']=='OUTRA MARCA' and not teste(brand='Outro')['ok']
assert teste(divergent=True)['grade']=='INCOMPATÍVEL'
print('OK medidas equivalentes e conflito detectado pela extensão')
from flexivel import revisar
for nome,marca,modelo,anuncio,fab,esperado in [
 ('FITA ALTA FUSÃO 5M','LINHA DEMO 23','5 METROS','FITA MARCA B AUTO FUSAO 5M','MARCA B','OUTRA MARCA'),
 ('FITA ALTA FUSÃO 5M','LINHA DEMO 23','5 METROS','FITA AUTAFUSAO 19X05M 23BRANCA MARCA DEMO','MARCA DEMO','PROVÁVEL'),
 ('BROCA MADEIRA 6MM','MARCA D','MADEIRA','BROCA P/ MADEIRA 06X93MM OUTRO','OUTRO','OUTRA MARCA'),
 ('BROCA MADEIRA 6MM','MARCA D','MADEIRA','BROCA P/ MADEIRA 08X93MM','OUTRO','INCOMPATÍVEL'),
 ('CORANTE LARANJA','MARCA A','LARANJA','CORANTE VERDE','OUTRO','INCOMPATÍVEL'),
 ('FLUIDO TESTE 350ML','MARCA C','FLUIDO TESTE','OLEO MARCA C FLUIDO TESTE 300ML','MARCA C','INCOMPATÍVEL'),
 ('FLUIDO TESTE',None,None,'OLEO MARCA C FLUIDO TESTE 300ML','MARCA C','PROVÁVEL')]:
    result=revisar([None,None,nome,marca,modelo,None,None],dict(name=anuncio,brand=fab))
    assert result[0]==esperado,(anuncio,result)
print('OK marcas alternativas, nomes simples e medidas')
def troca_marca(mantera):
    res={s:fake([('x',s)])['x',s] for s in sites}
    for site,r in res.items():
        card=r['cards'][0]
        if site!='Fornecedor 03' or not mantera:
            card.update(brand='Outra',name='Item TESTE 50ML verde AB123')
    return comparar(p,res)
ofertas,_,best,saving=troca_marca(False)
assert any(a['grade']=='OUTRA MARCA' for a in ofertas) and not best and saving is None
ofertas,_,best,saving=troca_marca(True)
assert best['site']=='Fornecedor 03' and not list(extras(ofertas,{},best))
print('OK alternativas mais caras fora das sugestões')

def faixas(jobs):
    dados=fake(jobs)
    for key,r in dados.items():
        c=r['cards'][0]
        c.update(price='R$ 3,74',text='REF. 1234')
        if key[1]=='Fornecedor 05':
            c.update(price='Por: R$ 3,03',text='REF. 1234\nDe 12 a 9996: R$ 2,90',min=12,max='0')
            r['cards'].append(dict(c,brand='Outra',max='42',code='123',text='REF. 1234\nDe 4 a 10000: R$ 2,79'))
    return dados
w=new()
row(w.worksheets[0],5,p)
atualizar(w,'manual',faixas)
s=w.worksheets[1]

assert [s.cell(i,12).value for i in range(5,8)]==['EXATO','CONFIRMAR SALDO','OUTRA MARCA']
assert [float(s.cell(i,8).value) for i in range(5,8)]==[3.74,2.90,2.79]
assert w.worksheets[7]['I5'].value==44.88
print('OK preço por quantidade, máximo zero, alternativa e total semanal')


