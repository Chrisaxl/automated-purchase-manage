from validacao import norm
def duplicados(p,pedidos,compras):
    rows=[(a[0],a[2],a[3],a[4],a[5],a[6],a[1],a[7],a[13] or 'Aberto') for a in pedidos if a is not p and a[13]!='Cancelado']
    rows.extend((a[0] or a[9] or 'Histórico',a[1],a[2],a[3],a[4],a[13],a[7],a[5],a[11] or 'Comprado') for a in compras if str(a[11]).upper()!='CANCELADO' and str(a[12] or '').strip().upper()!=str(p[0]).strip().upper())
    alerts=[]
    for id_,name,brand,model,code,ean,date,q,status in rows:
        if (p[6] and norm(p[6])==norm(ean)) or (p[5] and norm(p[5])==norm(code)) or (p[3] and p[4] and norm(p[3])==norm(brand) and norm(p[4])==norm(model)) or (norm(p[2]) and norm(p[2])==norm(name)):
            alerts.append(f'{name} • {id_} • {str(date)[:10]} • {q} un. • {status}')
    return ' / '.join(alerts)

