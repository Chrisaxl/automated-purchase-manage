"""Catálogo local sintético. A classificação usa o mesmo fluxo da pesquisa."""
PRODUTOS = [
    ('Caderno azul','A101',10,'Aberto'),
    ('Pasta verde','A102',8,'Aberto'),
    ('Envelope branco','A103',4,'Comprado'),
    ('Estojo cinza','A104',1,'Cancelado'),
    ('Bloco amarelo','A105',6,'Aberto'),
]

def simular(jobs, sites):
    out = {}
    for key in jobs:
        q, site = key[:2]
        termo = q.casefold().split('|')[0].strip()
        cards = []
        for nome, codigo, *_ in PRODUTOS[:-1]:
            if termo and (termo in nome.casefold() or termo == codigo.casefold()):
                i = list(sites).index(site)
                cards.append(dict(name=nome, brand='Marca Demo' if i!=3 else 'Marca Alternativa',
                    code=codigo, text='REF. '+codigo+'\nFrete: grátis', pack='UNIDADE', min=1,
                    max='100', price=f'R$ {4+(i+2)%5},50',url='https://'+sites[site]+'/'+codigo))
        out[key] = dict(sign=True,cards=cards,seconds=0,query=q,error='' if cards else 'Sem resultados')
    return out

def modelo():
    from gestor import new, row, agora, atualizar, sites
    w = new()
    for i,(nome,codigo,q,dec) in enumerate(PRODUTOS,5):
        row(w.worksheets[0],i,['DEMO-'+codigo,agora(),nome,'Marca Demo',None,codigo,None,q,
            'Demonstração','Normal',None,'Dados fictícios',None,dec])
    row(w.worksheets[3],5,['DEMO-P1','Pasta verde','Marca Demo',None,'A102',3,next(iter(sites)),
        agora(),19.50,'DEMO-01','Demonstração','Parcial','DEMO-A102'])
    atualizar(w,'manual',lambda jobs:simular(jobs,sites))
    return w
