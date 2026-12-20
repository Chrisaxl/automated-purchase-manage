import re,unicodedata
from flexivel import revisar
from fornecedores import adaptadores
from decimal import Decimal
from urllib.parse import urlsplit,unquote
from pesquisa import sites,cfg

def norm(v):
    return ' '.join(re.findall(r'[A-Z0-9]+',unicodedata.normalize('NFKD',str(v or '').upper()).encode('ascii','ignore').decode()))
def gtin(v):
    s=str(v)
    return len(s) in (8,12,13,14) and s.isdigit() and len(set(s))>1 and sum(int(x)*(3 if i%2 else 1) for i,x in enumerate(s[::-1]))%10==0
def validar(p):
    if not isinstance(p[2],str) or not isinstance(p[8],str) or not norm(p[2]) or not norm(p[8]) or type(p[7])!=int or p[7]<=0:return 'Confira produto, solicitante e quantidade inteira'
    if p[6] and not gtin(p[6]):return 'GTIN inválido'
    if any(str(x).startswith('=') for x in p):return 'Revise fórmulas no cadastro'
    return ''
def compat(p,c):
    def medidas(text):
        text=re.sub(r'(?<=\d)\s*[x×]\s*(?=\d)','x',str(text),flags=re.I)
        return re.sub(r'(?<=\d)\s+(?=(?:ML|KG|MM|CM|L|W|V|G|A|M)\b)','',text,flags=re.I)
    name=norm(medidas(c['name']))
    brand=norm(c['brand'])
    b,m,ref,e=map(norm,p[3:7])
    def has(t):return bool(t and ' '+t+' ' in ' '+name+' ')
    if b and brand and b!=brand:return 'INCOMPATÍVEL'
    if e and c.get('ean') and e!=c['ean']:return 'INCOMPATÍVEL'
    if ref and c.get('ref') and ref!=norm(c['ref']):return 'INCOMPATÍVEL'
    dims=lambda s:set(re.findall(r'\b\d+(?:[.,]\d+)?\s*(?:ML|KG|MM|CM|L|W|V|G|A|M)\b',medidas(s).upper()))
    if dims(p[2]) and dims(c['name']) and not dims(p[2])<=dims(c['name']):return 'INCOMPATÍVEL'
    tokens=set(norm(medidas(p[2])).split())
    if not (tokens & set(name.split())) and not (has(m) or has(ref) or (e and e==c.get('ean'))):return 'NÃO VERIFICADO'
    identity=(e and e==c.get('ean')) or (ref and ref==norm(c.get('ref')) and b==brand and b)
    colors=set('AZUL VERDE AMARELO VERMELHO PRETO BRANCO ROSA ROXO CINZA LARANJA MARROM'.split())
    if tokens & colors and set(name.split()) & colors and tokens & colors != set(name.split()) & colors:return 'INCOMPATÍVEL'
    if identity and (not e or e==c.get('ean')) and (not ref or ref==norm(c.get('ref'))) and (not b or b==brand) and (not m or has(m)) and tokens<=set(name.split()):
        return 'EXATO'
    return 'PROVÁVEL'
def money(s):
    a=re.fullmatch(r'(?:Por:\s*)?R\$\s*([\d.]+,\d{2})',s.strip(),re.I)
    return Decimal(a[1].replace('.','').replace(',','.')) if a else None
def pagamento(text):
    forma=cfg['preferencias']['pagamento']
    vezes=str(cfg['preferencias']['parcelas'])+'x'
    padrao=re.escape(forma)+r'[ :\-]*(?:em )?'+vezes[:-1]+r'\s*x'
    match=re.search(r'(?im)^\s*'+padrao+r'(?: de (R\$\s*[\d.]+,\d{2}))? *(sem juros|com juros)? *$',text)
    if match:return [forma,vezes,money(match[1]) if match[1] else None,match[2] or 'Juros não informados']
    if re.search(r'(?im)^(?:'+re.escape(forma)+'|'+padrao+r') indisponível\s*$',text):
        return [None,None,None,'CONDIÇÃO DE PAGAMENTO INDISPONÍVEL']
    return [None,None,None,forma+' '+vezes+' não verificado']
def offer(p,site,c):
    u=urlsplit(c['url'])
    if u.scheme!='https' or u.netloc not in (sites[site],'www.'+sites[site]) or u.query or u.fragment or re.search('carrinho|checkout|pagamento|finalizar|boleto|pedido|comprar|adicionar|/cart/',unquote(u.path),re.I):raise ValueError('Link não validado')
    txt=c.get('text') or ''
    for key,pat in [('ref',r'\bREF(?:ERÊNCIA)?[.: ]+([\w.-]+)'),('ean',r'\b(?:EAN|GTIN)[: ]+(\d+)')]:
        found=re.search(pat,txt,re.I)
        if found:c[key]=found[1]
    strict=compat(p,c)
    grade,why=revisar(p,c)
    if strict=='EXATO' and not c.get('divergent') and grade=='PROVÁVEL':
        grade,why='EXATO',''
    elif strict=='INCOMPATÍVEL' and (p[5] and c.get('ref') and norm(p[5])!=norm(c['ref']) or p[6] and c.get('ean') and str(p[6])!=c['ean']):
        grade,why='INCOMPATÍVEL','Identificador diferente'
    elif c.get('divergent') and strict=='EXATO':
        grade,why='INCOMPATÍVEL','Divergência no catálogo'
    pack=c['pack'].strip().upper()
    factor=adaptadores[site](pack)
    q=p[7]
    price=None if c.get('conflict') else money(c['price'])
    if price and price<=0:price=None
    if price and factor==1 and not c.get('conflict'):
        for lo,hi,v in re.findall(r'(?im)^De (\d+) a (\d+): *(R\$\s*[\d.]+,\d{2}) *$',txt):
            if int(lo)<=q<=int(hi) and money(v) and money(v)<price:
                price=money(v)
                break
    minimum=c['min']*factor if factor else None
    limit=int(c['max']) if str(c.get('max')).isdigit() else None
    status='Oferta ativa • confirmar saldo'
    if re.search(r'\b(esgotado|indisponível|sem estoque)\b',txt.split('Adicionar')[0],re.I) :status='Indisponível'
    elif not price:status='Sem preço ou saldo confirmado'
    elif not factor:status='Embalagem a validar'
    elif q%factor or q<minimum:status='Fora dos limites'
    elif limit==0:status='Confirmar saldo • máximo zero no site'
    elif limit is not None and q>factor*limit:status='Fora dos limites'
    elif not limit:status='Saldo não informado'
    unit=price/factor if factor and price else None
    total=price*(q//factor) if unit and not q%factor and q>=minimum and (not limit or q<=limit*factor) else None
    pay,parts,value,condition=pagamento(txt)
    notes=' | '.join(line.strip() for line in txt.splitlines() if re.search(r'R\$|juros|cartão|boleto|pix|frete|desconto',line,re.I))
    freight=None
    fr=re.search(r'(?im)^Frete: *(R\$\s*[\d.]+,\d{2}|grátis) *$',txt)
    if fr:freight=money(fr[1]) if fr[1].lower()!='grátis' else Decimal(0)
    if total:total+=freight or 0
    return dict(c=c,grade=grade,unit=unit,total=total,minimum=minimum,status=status,pay=pay,parts=parts,value=value,condition=condition,notes=' | '.join(filter(None,[why,notes])),freight=freight,site=site,
        ok=bool(grade=='EXATO' and total and status.startswith('Oferta') and not condition.startswith('CONDIÇÃO')))
def provavel_elegivel(a):
    return bool(a['grade']=='PROVÁVEL' and a['total'] and a['total']>0
                and a['status'].startswith('Oferta') and not a['condition'].startswith('CONDIÇÃO'))

def extras(offers,errors,best):
    # Linhas informativas, fora do total recomendado.
    for outra in (False,True):
        elegiveis=[a for a in offers if a['site'] not in errors and a['total']
            and not a['condition'].startswith('CONDIÇÃO')
            and (not best or a['total']<best['total'])
            and ((outra and a['grade']=='OUTRA MARCA' and a['status'].startswith('Oferta'))
                 or (not outra and a['grade'] in ('EXATO','PROVÁVEL') and
                     a['status'].startswith(('Confirmar saldo','Saldo não informado'))))]
        if elegiveis:yield min(elegiveis,key=lambda a:a['total'])

def comparar(p,results):
    offers=[]
    errors={}
    for site in sites:
        r=results[site]
        if r.get('error'):errors[site]=r['error']
        elif not r.get('sign'):errors[site]='Sessão não confirmada'
        pool=[]
        for c in r.get('cards',[]):
            try:pool.append(offer(p,site,c))
            except Exception as ex:errors[site]='Dados a revisar • '+type(ex).__name__
        pool.sort(key=lambda a:(['EXATO','PROVÁVEL','OUTRA MARCA','NÃO VERIFICADO','INCOMPATÍVEL'].index(a['grade']),not bool(a['total']),not bool(a['unit']),-len(set(norm(p[2]).split()) & set(norm(a['c']['name']).split())),not a['ok']))
        if len({a['c']['code'] for a in pool if a['grade']=='EXATO'})>1:errors[site]='Múltiplos códigos exatos • conferir variações'
        # Preserve o menor custo elegível antes do limite de exibição.
        pool.sort(key=lambda a:(0 if a['ok'] else 1 if provavel_elegivel(a) else 2 if a['total'] and a['grade'] in ('OUTRA MARCA','PROVÁVEL','EXATO') else 3,
                                a['total'] or 0))
        offers.extend(pool[:cfg['limite_por_site']])
    # Alternativas ficam fora da escolha automática e da economia.
    for a in offers:
        if a['grade']=='OUTRA MARCA' and (a['site'] in errors or not a['total'] or not a['status'].startswith('Oferta') or a['condition'].startswith('CONDIÇÃO')):
            a['grade']='INCOMPATÍVEL'
            a['notes']='Fora da seleção de alternativas. '+a['notes']
    valid=[a for a in offers if a['ok'] and a['site'] not in errors]
    valid.sort(key=lambda a:(a['total'],not a['pay'],a['freight'] is None))
    best=valid[0] if valid else min(
        (a for a in offers if a['site'] not in errors and provavel_elegivel(a)),
        key=lambda a:(a['total'],not a['pay'],a['freight'] is None),default=None)
    savings=None
    if len(valid)>1 and len({(a['freight'] is None,a['condition'],a['parts']) for a in valid})==1:
        savings=valid[-1]['total']-best['total']
    return offers,errors,best,savings

