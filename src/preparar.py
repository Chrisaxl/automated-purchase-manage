"""Cria a base uma vez. Novas execuções preservam os registros."""
from configuracao import BASE, ROOT, cfg, sites
from excel import FILE, new, save
from demo import modelo
import json, os

def iniciar():
    ROOT.mkdir(parents=True,exist_ok=True)
    os.chdir(ROOT)
    if not FILE.exists():
        if not cfg['demo'] and (ROOT/'backups').exists():
            raise FileNotFoundError('Base ausente. Confira o caminho e restaure o backup antes de continuar.')
        FILE.parent.mkdir(parents=True,exist_ok=True)
        save(modelo() if cfg['demo'] else new(),FILE,None)

def manifesto():
    if cfg['demo']:
        raise ValueError('A demonstração dispensa a extensão')
    return dict(manifest_version=3,name='Automated Purchase Manager',version='1.0.0',
        permissions=['scripting','storage'],
        host_permissions=['http://127.0.0.1/*']+['https://'+h+'/*' for h in sites.values()])

if __name__=='__main__':
    iniciar()
    if not cfg['demo']:
        (BASE/'src/extensao/manifest.json').write_text(json.dumps(manifesto(),indent=2),encoding='utf8')
    print(FILE.resolve())
