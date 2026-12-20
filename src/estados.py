"""Reconciliação local. Decisão humana e quantidade recebida são independentes."""
from collections import defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
import json,uuid
from excel import records,row,fill,names,sites
from validacao import norm,validar

FINAIS=('COMPRADO','CANCELADO')
PALETA={'PENDENTE':'FFC1BC','ENCONTRADO':'B7E6C8','AGUARDANDO COMPRA':'B7DBFF',
        'COMPRADO':'DADFE6','COMPRA PARCIAL':'FFE598','INDISPONÍVEL':'F5C3BC','CANCELADO':'DADFE6'}

def chave(x):return str(x or '').strip().upper()
def assinatura(p):
    return sha256(json.dumps([p[0],*p[2:8],p[12],p[13],p[16]],ensure_ascii=False,default=str).encode()).hexdigest()
def autor(texto):
    return str(texto or 'Não informado').strip()[:100]
def status(s,i,nome):
    c=s.cell(i,11)
    c.value=nome
    c.fill=fill(PALETA[nome])
def limpar_saidas(w,ids):
    if not ids:return
    # Reconstruir os links, pois delete_rows não recalcula a referência do hyperlink.
    for idx in (1,2,4):
        s=w.worksheets[idx]
        mantidas=[]
        excluir=False
        for n,a in records(s):
            if chave(a[0]) in ids:
                excluir=True
                continue
            if idx!=4:
                link=s.cell(n,13).hyperlink
                if link:a[12]=link.target
            mantidas.append(a)
        if not excluir:continue
        s.delete_rows(5,s.max_row-4)
        for n,a in enumerate(mantidas,5):
            formula=()
            if idx==1 and a[9]:a[9]=f'=ROUND(H{n}*I{n}+U{n},2)';formula=(10,)
            if idx==2 and a[6]:a[6]=f'=ROUND(E{n}*F{n}+I{n},2)';formula=(7,)
            row(s,n,a,formula)

def conciliar(w,now,responsavel=None):
    req,_,_,hist,pend,_,log,_=w.worksheets
    for s in (req,hist):
        if any(c.data_type=='f' for line in s.iter_rows(min_row=5) for c in line):
            raise ValueError('Use valores, sem fórmulas, no cadastro e no histórico')
    por_id={}
    for i,p in records(req):
        if not p[0]:
            p[0]='P-'+uuid.uuid4().hex[:12].upper()
            req.cell(i,1).value=p[0]
        if not p[1]:
            p[1]=now
            req.cell(i,2).value=now
            req.cell(i,2).number_format='dd/mm/yyyy'
        k=chave(p[0])
        if not k or k in por_id:raise ValueError(f'ID repetido ou vazio na linha {i}')
        por_id[k]=(i,p)
    totais=defaultdict(int)
    ids=set()
    notas=set()
    responsaveis={}
    proxima_linha=5
    for i,h in records(hist):
        proxima_linha=i+1
        if not h[0]:
            h[0]='C-'+uuid.uuid4().hex[:12].upper()
            hist.cell(i,1).value=h[0]
        cid=chave(h[0])
        if cid in ids:raise ValueError(f'ID de compra repetido na linha {i}')
        ids.add(cid)
        if chave(h[11])=='CANCELADO':continue
        if type(h[5])!=int or h[5]<=0:raise ValueError(f'Quantidade de compra inválida na linha {i}')
        k=chave(h[12])
        documento=(chave(h[6]),chave(h[9]),k or (norm(h[1]),norm(h[2]),norm(h[3]),norm(h[4])))
        if h[9] and documento in notas:raise ValueError(f'Compra já registrada na linha {i}')
        notas.add(documento)
        if not k:continue
        if k not in por_id:raise ValueError(f'ID de pedido desconhecido no histórico, linha {i}')
        p=por_id[k][1]
        if not cid.startswith('REG-') and (not h[9] or not h[10] or h[6] not in sites or not isinstance(h[7],date) or not isinstance(h[8],(int,float,Decimal)) or h[8]<=0):
            raise ValueError(f'Complete fornecedor, data, valor, número e responsável na compra {i}')
        if not h[1] or norm(h[1])!=norm(p[2]):raise ValueError(f'Use o nome da solicitação no histórico, linha {i}')
        if h[13] and p[6] and chave(h[13])!=chave(p[6]):raise ValueError(f'GTIN divergente na compra {i}')
        totais[k]+=h[5]
        responsaveis[k]=h[10]
    remover=set()
    ativos={}
    for k,(i,p) in por_id.items():
        total=p[7]
        valido=type(total)==int and total>0
        comprado=totais[k]
        antes=chave(p[20])
        decisao=chave(p[13]) or 'ABERTO'
        if decisao not in ('ABERTO','REPETIÇÃO AUTORIZADA',*FINAIS):
            raise ValueError(f'Decisão inválida na linha {i}')
        # Aceitar também um fechamento digitado em K, sem reabrir decisões finais.
        if chave(p[10]) in FINAIS and decisao not in FINAIS:
            decisao=chave(p[10])
        if antes in FINAIS and decisao!=antes:raise ValueError(f'Decisão final protegida na linha {i}')
        if antes in FINAIS and not valido:raise ValueError('Quantidade inválida em pedido encerrado')
        if antes=='CANCELADO' and comprado!=p[16]:raise ValueError('Pedido cancelado não aceita alteração de quantidade comprada')
        if (comprado or decisao=='COMPRADO') and (not valido or comprado>total):
            raise ValueError(f'Quantidade adquirida excede a solicitação ou total inválido na linha {i}')
        if decisao=='COMPRADO' and comprado<total:
            if antes=='COMPRADO':raise ValueError(f'Histórico incompleto para registro encerrado na linha {i}')

            if validar(p):raise ValueError('Complete o cadastro antes de confirmar a compra.')
            # A decisão explícita confirma a quantidade. Não inferir data, valor ou loja.
            row(hist,proxima_linha,['REG-'+uuid.uuid4().hex[:12].upper(),p[2],p[3],p[4],p[5],total-comprado,
                None,None,None,None,autor(responsavel if antes else None),'A confirmar',p[0],p[6]])
            proxima_linha+=1
            comprado=total
        saldo=total-comprado if valido else None
        final=decisao in FINAIS
        if final:req.cell(i,14).value=p[13]=decisao.title()
        p[16]=comprado
        sig=assinatura(p)
        mudou=sig!=p[21]
        alterado=antes!=decisao or req.cell(i,17).value!=comprado
        # Na migração preservar cotações de pedidos antigos sem mudança de saldo.
        if not p[21] and p[14] and not comprado and not final and valido:
            mudou=False
        if mudou or final or saldo==0:remover.add(k)
        if mudou:
            req.cell(i,22).value=sig
            req.cell(i,16).value=None
            if not final:req.cell(i,15).value=None
        req.cell(i,17).value=comprado
        req.cell(i,18).value=saldo
        req.cell(i,21).value=decisao
        req.row_dimensions[i].hidden=final
        if alterado:
            pessoa=autor(responsavel if (antes or not final) else None)
            req.cell(i,19).value=now
            req.cell(i,19).number_format='dd/mm/yyyy hh:mm'
            req.cell(i,20).value=pessoa
            if final or comprado or antes:
                row(log,max(5,log.max_row+1),[now.date(),now.time(),p[2],None,
                    f'{decisao} • adquiridas {comprado} • saldo {saldo}',None,'Registro local',None,0,p[0],pessoa])
        if final:
            status(req,i,decisao)
            continue
        if saldo==0:
            status(req,i,'ENCONTRADO')
            req.cell(i,16).value='Saldo zero • confirme Comprado na decisão'
            continue
        if comprado:status(req,i,'COMPRA PARCIAL')
        elif mudou or p[10] not in PALETA:status(req,i,'PENDENTE')
        copia=p.copy()
        copia[7]=saldo if valido else total
        ativos[i]=copia
    limpar_saidas(w,remover)
    # Na primeira leitura de bases antigas, traduzir o estado conforme as listas existentes.
    grupos={chave(a[0]) for _,a in records(w.worksheets[1]) if a[11] in ('EXATO','PROVÁVEL')}
    encontrados={chave(a[0]) for _,a in records(w.worksheets[2]) if a[3] in ('EXATO','PROVÁVEL','OUTRA MARCA')}
    for i,p in ativos.items():
        if p[21] or p[16]:continue
        if chave(p[0]) in grupos:status(req,i,'AGUARDANDO COMPRA')
        elif chave(p[0]) in encontrados:status(req,i,'ENCONTRADO')
    pendentes={chave(r[0]) for _,r in records(pend)}
    for i,p in ativos.items():
        k=chave(p[0])
        if k in remover and k not in pendentes:
            row(pend,max(5,pend.max_row+1),[p[0],p[2],p[5] or p[6],p[7],'Aguardando nova pesquisa',None,None,None,req.cell(i,11).value,p[11]])
    return ativos

