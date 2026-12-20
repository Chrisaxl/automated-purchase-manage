from pathlib import Path
if (Path(__file__).resolve().parents[1]/'config.json').exists():
    raise RuntimeError('Execute python tests/verificar.py para isolar a configuração')
from unittest.mock import patch
from preparar import iniciar, manifesto
from configuracao import BASE, ROOT, cfg, sites, ler
from gestor import executar, proxima, FILE, load_workbook, datetime
from painel import registrar, abrir_produto
from validacao import pagamento
from pathlib import Path
import json

from contextlib import chdir
from tempfile import TemporaryDirectory
with TemporaryDirectory() as tmp,chdir(tmp),patch('preparar.ROOT',Path(tmp)),patch('gestor.ROOT',Path(tmp)):
    ROOT=Path(tmp)
    with patch('subprocess.Popen',side_effect=AssertionError),patch('socket.getaddrinfo',side_effect=AssertionError):
        iniciar()
        abrir_produto('https://fornecedor01.example/produto')
        old=FILE.read_bytes()
        iniciar()
        assert old==FILE.read_bytes()
        registrar(0,None,{2:'Caderno',7:'2',8:'Demo',13:'Aberto'},old)
        assert executar('manual')==0
        w=load_workbook(FILE)
        p,s,c,h,d,f,l,r=w.worksheets
        assert p['R6'].value==5 and p['K6'].value=='COMPRA PARCIAL'
        assert p['K7'].value=='COMPRADO' and p['K8'].value=='CANCELADO'
        assert p['K9'].value=='INDISPONÍVEL' and p['K10'].value=='AGUARDANDO COMPRA'
        assert s['D5'].value=='Fornecedor 05' and s['H5'].value==5.5 and not s['M5'].hyperlink
        assert d['A5'].value=='DEMO-A105' and r['A5'].value and c.max_row==24
        assert executar('relatorio')==0 and list(Path(cfg['relatorios']).glob('*.xlsx'))
    assert proxima(datetime(2026,12,18,11))==datetime(2026,12,21,10)
    with patch.dict(cfg,preferencias=dict(pagamento='Cartão',parcelas=5)):
        assert pagamento('Cartão 5x')[:2]==['Cartão','5x']
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as t:
        arq=Path(t)/'teste.json'
        dados=json.loads((BASE/'config.example.json').read_text('utf8'))
        dados['fornecedores'].append(dict(nome='Fornecedor 06',url='https://fornecedor06.example'))
        arq.write_text(json.dumps(dados))
        assert len(ler(arq)[1])==6
        dados['demo']=False
        arq.write_text(json.dumps(dados))
        try:ler(arq)
        except ValueError:pass
        else:raise AssertionError('Domínio fictício aceito em modo real')
        print('OK demonstração offline, configuração, cadastro, ranking, saldo, agenda e relatório')
