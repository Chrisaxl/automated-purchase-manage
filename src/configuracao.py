from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
import json, re

BASE = Path(__file__).resolve().parents[1]
DIAS = ('segunda','terca','quarta','quinta','sexta','sabado','domingo')

def ler(arquivo):
    c = json.loads(arquivo.read_text(encoding='utf-8-sig'))
    if type(c['demo']) is not bool:
        raise ValueError('demo deve ser true ou false')
    ZoneInfo(c['fuso'])
    for dia, hora in c['agenda'].items():
        if dia not in DIAS or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', hora):
            raise ValueError('Confira dias e horários')
    if c['dia_relatorio'] not in c['agenda'] or len(c['agenda']) < 2:
        raise ValueError('Defina o relatório e ao menos um dia de pesquisa')
    pref = c['preferencias']
    if not pref['pagamento'].strip() or any(type(n)!=int or n<1 for n in (pref['parcelas'],c['espera'],c['limite_por_site'])):
        raise ValueError('Confira pagamento, parcelas, espera e limite')
    if not c['empresa'].strip() or not all(isinstance(t,str) for t in c['categorias']):
        raise ValueError('Confira empresa e categorias')
    for campo in ('excel','relatorios'):
        p=Path(c[campo])
        if p.anchor or '..' in p.parts or not p.parts:
            raise ValueError('Use caminhos relativos ao diretório de trabalho')
    if Path(c['excel']).suffix.lower()!='.xlsx' or Path(c['excel']).name.lower()=='gestao_pedidos_modelo.xlsx':
        raise ValueError('Use um arquivo .xlsx diferente do modelo')
    hosts = {}
    for item in c['fornecedores']:
        nome = item['nome'].strip()
        u = urlsplit(item['url'])
        host = u.hostname or ''
        if (not nome or nome.startswith('=') or nome in hosts or host in hosts.values()
            or not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]+',host)
            or u.scheme!='https' or u.netloc!=host or u.path not in ('','/') or u.query or u.fragment):
            raise ValueError('Use nomes e domínios HTTPS únicos, sem caminhos ou credenciais')
        reservado = host.endswith(('.example','.invalid','.test','.localhost')) or any(
            host==d or host.endswith('.'+d) for d in ('example.com','example.org','example.net'))
        if reservado != c['demo']:
            raise ValueError('Separe os domínios de demonstração dos reais')
        hosts[nome] = host
    if not hosts:
        raise ValueError('Cadastre um fornecedor')
    return c, hosts

local = BASE/'config.json'
cfg,sites = ler(local if local.exists() else BASE/'config.example.json')
ROOT = (BASE/cfg['trabalho']/('demo' if cfg['demo'] else 'local')).resolve()
PREF = cfg['preferencias']
ROTULO = ('DEMO • ' if cfg['demo'] else '') + cfg['empresa']
