"""Triagem para revisão humana. Não atribui a classificação EXATO."""
import re,unicodedata
from configuracao import cfg
from decimal import Decimal
from difflib import SequenceMatcher

def limpar(v):
    s=unicodedata.normalize('NFKD',str(v or '').upper()).encode('ascii','ignore').decode()
    s=re.sub(r'\b(?:ALTA|AUTA|AUTO)\s*FUSAO\b','AUTOFUSAO',s)
    s=re.sub(r'\bMETROS?\b','M',s)
    s=re.sub(r'(\d)\s+(?=MM\b|CM\b|ML\b|KG\b|M\b|G\b|L\b|W\b|V\b)',r'\1',s)
    return re.sub(r'\s+',' ',s).strip()

def medidas(s):
    result={}
    for pair in re.finditer(r'(?<![\d.,])(\d+(?:[.,]\d+)?)\s*X\s*(\d+(?:[.,]\d+)?)(MM|CM|M)\b',s):
        if 'BROCA' in s and pair[3]=='MM':
            result.setdefault('diametro',set()).add(Decimal(pair[1].replace(',','.')))
    for n,u in re.findall(r'(?<![\d.,])(\d+(?:[.,]\d+)?)(ML|L|KG|G|V|W|MM|CM|M)\b',s):
        k,f={'L':('ML',1000),'KG':('G',1000),'CM':('MM',10),'M':('MM',1000)}.get(u,(u,1))
        result.setdefault(k,set()).add(Decimal(n.replace(',','.'))*f)
    return result

def palavras(s):
    s=re.sub(r'\b\d+(?:[.,]\d+)?(?:ML|L|KG|G|V|W|MM|CM|M)\b',' ',s)
    return [t for t in re.findall('[A-Z0-9]+',s) if t not in {'A','O','E','DE','DA','DO','DAS','DOS','PARA','P','EM','COM','SEM'}]

def revisar(p,c):
    produto=limpar(p[2])
    marca=limpar(p[3])
    anuncio=limpar(c['name'])
    fabricante=limpar(c['brand'])
    modelo=limpar(p[4])
    if re.fullmatch(r'\d+M',fabricante):anuncio=re.sub(r'\b'+fabricante+r'\b','',anuncio).strip()
    if marca and produto!=marca:produto=produto.replace(' '+marca+' ',' ').removesuffix(' '+marca).removeprefix(marca+' ')
    pedido=produto+' '+modelo
    if re.search(r'\b(?:JOGO|KIT|CONJUNTO)\b',anuncio) and not re.search(r'\b(?:JOGO|KIT|CONJUNTO)\b',pedido):
        return 'INCOMPATÍVEL','Conjunto em vez de peça individual'
    atual=medidas(anuncio)
    esperado=medidas(pedido)
    faltam=[]
    for k,nums in esperado.items():
        valores=atual.get('diametro') if k=='MM' and 'BROCA' in produto and 'diametro' in atual and len(nums)==1 else atual.get(k)
        if not valores:return 'NÃO VERIFICADO','Medida não confirmada'
        elif not nums<=valores:return 'INCOMPATÍVEL','Medida diferente'
    cores=set('VERDE AZUL ROSA CINZA ROXO LARANJA MARROM AMARELO PRETO BRANCO VERMELHO'.split())
    def cor(s):
        return {re.sub(r'A$','O',v) if v in ('PRETA','BRANCA','AMARELA','VERMELHA','ROXA') else v for v in palavras(s)} & cores
    if cor(pedido) and cor(anuncio) and cor(pedido)!=cor(anuncio):return 'INCOMPATÍVEL','Cor diferente'
    for a,b in [('COM CABO','SEM CABO'),('COM FIO','SEM FIO'),('MACHO','FEMEA')]:
        if (a in pedido and b in anuncio) or (b in pedido and a in anuncio):return 'INCOMPATÍVEL','Variação diferente'
    termos=palavras(produto)
    alvo=set(palavras(anuncio+' '+fabricante))
    if not termos:return 'NÃO VERIFICADO','Falta descrição'
    for t in termos:
        if t in alvo:continue
        if len(t)>=5 and t.isalpha() and any(v.isalpha() and v[:2]==t[:2] and SequenceMatcher(None,t,v).ratio()>=.84 for v in alvo):
            faltam.append('grafia')
        else:return 'NÃO VERIFICADO','Descrição parcial'
    if modelo and not medidas(modelo) and not set(palavras(modelo))<=alvo:faltam.append('modelo')
    if p[5] and limpar(p[5])!=limpar(c.get('ref')):faltam.append('referência')
    if p[6] and str(p[6])!=str(c.get('ean')):faltam.append('GTIN')
    if marca and not fabricante:faltam.append('marca')
    outra=bool(marca and fabricante and fabricante!=marca)
    if any(marca.startswith(limpar(linha)) and fabricante==limpar(fab) for linha,fab in cfg.get('linhas_de_marca',{}).items()):
        outra=False
        if marca not in anuncio:faltam.append('linha da marca')
    if outra and faltam:return 'NÃO VERIFICADO','Outra marca com especificações não confirmadas'
    if outra:return 'OUTRA MARCA','Alternativa para revisão • solicitada '+marca+' • encontrada '+fabricante
    if c.get('divergent') and not esperado:return 'NÃO VERIFICADO','Verifique a variação'
    return 'PROVÁVEL','Conferir '+(', '.join(dict.fromkeys(faltam)) if faltam else 'identidade e embalagem')

