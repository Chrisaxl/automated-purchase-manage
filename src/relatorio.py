from datetime import timedelta,datetime,date
from excel import records,row,names
def semanal(w,now):
    start=now.date()-timedelta(days=now.weekday())
    def recente(t):
        return isinstance(t,date) and start<=(t.date() if isinstance(t,datetime) else t)<start+timedelta(days=7)
    base=[p for _,p in records(w[names[0]])]
    ativos=[p for p in base if p[10] not in ('CANCELADO','COMPRADO') and p[17]!=0]
    ids={p[0] for p in ativos}
    sugs=[a for _,a in records(w[names[1]]) if a[0] in ids and a[11] in ('EXATO','PROVÁVEL')]
    found={a[0] for _,a in records(w[names[2]]) if a[0] in ids and a[3] in ('EXATO','PROVÁVEL','OUTRA MARCA')}
    pend=[a for _,a in records(w[names[4]]) if a[0] in ids]
    savings=[float(a[19]) for a in sugs if a[19] is not None]
    s=w[names[7]]
    i=next((i for i,r in records(s) if str(r[0])[:10]==str(start)),max(5,s.max_row+1))
    fechados=[p[10] for p in base if recente(p[18])]
    confirmar=sum(p[17]==0 and p[10] not in ('COMPRADO','CANCELADO') for p in base)
    rec='Confirme os saldos zerados.' if confirmar else 'Revise pendências e valide as ofertas.' if pend else 'Confirme saldo, frete e pagamento.' if sugs else 'Sem sugestões.'
    row(s,i,[start,sum(recente(p[14]) for p in ativos),len(found),sum(p[10]=='INDISPONÍVEL' for p in ativos),
             sum(bool(p[15]) for p in ativos),len(pend),len(sugs),sum(savings) if savings else None,
             sum(round(float(a[7])*a[8]+float(a[20] or 0),2) for a in sugs),now,rec,
             fechados.count('COMPRADO'),sum(p[10]=='COMPRA PARCIAL' for p in ativos),
             fechados.count('CANCELADO'),confirmar,len(ativos)])

