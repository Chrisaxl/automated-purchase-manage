from excel import *
from configuracao import DIAS
from pesquisa import ROOT,pesquisar
from validacao import validar,comparar,money,extras
from historico import duplicados
from relatorio import semanal
from zoneinfo import ZoneInfo
from datetime import timedelta
from io import BytesIO
import sys,logging,msvcrt
from estados import conciliar,status as definir_status

def agora():return datetime.now(ZoneInfo(cfg['fuso'])).replace(tzinfo=None,microsecond=0)
def proxima(t):
    for d in range(8):
        dia=t+timedelta(days=d)
        nome=DIAS[dia.weekday()]
        if nome in cfg['agenda'] and nome!=cfg['dia_relatorio']:
            h,m=map(int,cfg['agenda'][nome].split(':'))
            prevista=dia.replace(hour=h,minute=m,second=0,microsecond=0)
            if prevista>t:return prevista
def atualizar(w,mode,consult=pesquisar):
    now=agora()
    req,sug,comp,hist,pend,_,log,rep=w.worksheets
    preparar(w)
    pedidos=conciliar(w,now)
    if mode in ('relatorio','sincronizar'):
        semanal(w,now)
        return
    compras=[a for _,a in records(hist)]
    checks={}
    jobs={}
    for i,p in pedidos.items():
        err=validar(p)
        dup=duplicados(p,pedidos.values(),compras)
        term=str(p[12] or p[2]).strip()[:120]
        if not p[12] and p[3] and '|' not in term:
            import re
            term=re.sub(r'(?i)(?<!\w)'+re.escape(str(p[3]).strip())+r'(?!\w)','',term).strip() or term
            term+=' | '+str(p[3]).strip()[:60]
        code=str(p[6] or p[5] or '').strip()[:120] if not p[12] else ''
        q=code or term
        keys={site:(q,site,term) if code else (q,site) for site in sites}
        checks[i]=(err,dup,q,keys)
        if not err:jobs.update(dict.fromkeys(keys.values()))
    try:
        results=consult(jobs) if jobs else {}
    except InterruptedError:raise
    except (OSError,TimeoutError) as exc:
        logging.error('Falha de comunicação %s',type(exc).__name__)
        results={}
    for key in jobs:
        if not isinstance(results.get(key),dict):results[key]={'error':'Consulta sem resposta'}
    for s in (sug,comp,pend):
        if s.max_row>4:s.delete_rows(5,s.max_row-4)
    prox={s:s.max_row+1 for s in (log,pend,sug,comp)}
    def add(s,vals,f=()):
        row(s,prox[s],vals,f)
        prox[s]+=1
    for i,p in pedidos.items():
        err,dup,q,keys=checks[i]
        blocked=dup and p[13]!='Repetição autorizada'

        reason=err
        offers=[]
        answered=[]
        if not err:
            batch={s:results[keys[s]] for s in sites}
            offers,errors,best,saving=comparar(p,batch)
            for site,r in batch.items():
                rows=[a for a in offers if a['site']==site]
                issue=errors.get(site,'')
                if not issue or issue=='Sem resultados':answered.append(site)
                if not rows:add(comp,[p[0],site,None,'NÃO VERIFICADO',None,p[7],None,issue or 'Sem resultados',None,None,None,None,None,None,None,None,now,'Pendente'])
                for a in rows:
                    c=a['c']
                    result=('Menor custo conhecido' if a['grade']=='EXATO' else 'Menor custo provável • revisar') if a is best and not blocked else issue or ('Encontrado' if a['grade']=='EXATO' else 'Outra marca • revisar' if a['grade']=='OUTRA MARCA' else 'Aguardando validação')
                    n=prox[comp]
                    add(comp,[p[0],site,c['name'],a['grade'],a['unit'],p[7],f'=ROUND(E{n}*F{n}+I{n},2)' if a['total'] else None,a['status'],a['freight'],a['minimum'],a['condition'],a['parts'],c['url'],c['pack'],c['code'],c['brand'],now,result,a['notes'],a['value'],a['pay'],money(c['price'])],(7,))
                add(log,[now.date(),now.time(),p[2],site,rows[0]['grade'] if rows else 'Sem oferta',rows[0]['unit'] if rows else None,'Revisar' if issue else 'Consultado',issue,r.get('seconds'),p[0],' → '.join(r.get('tried') or [q])+(' • melhor: '+r['query'] if r.get('query') else '')])
                logging.info('%s %s %s %s',p[0],site,len(rows),issue or 'OK')
            if best and not blocked:
                a=best
                if a['grade']=='PROVÁVEL':
                    reason='Menor custo provável em Sugestões de compra. Confirme o produto antes de comprar.'
                    a['notes']='PROVÁVEL • requer validação. '+a['notes']
                c=a['c']
                n=prox[sug]
                add(sug,[p[0],p[2],c['name'],a['site'],c['brand'],p[4],c['code'],a['unit'],p[7],f'=ROUND(H{n}*I{n}+U{n},2)',a['status'],a['grade'],c['url'],a['pay'],a['parts'],a['value'],a['condition'],now,('Cobertura parcial. ' if errors else '')+'Confirmar frete e saldo. '+a['notes'],saving,a['freight']],(10,))
            elif blocked:reason='POSSÍVEL PEDIDO DUPLICADO'
            elif all(any(a['site']==s and a['grade']=='EXATO' and a['status']=='Indisponível' for a in offers) for s in sites) and not errors:reason='Indisponível em todos os catálogos'
            else:
                alternativas=sum(a['grade']=='OUTRA MARCA' for a in offers)
                provaveis=sum(a['grade']=='PROVÁVEL' for a in offers)
                reason=(f'{alternativas} opções de outra marca. ' if alternativas else '')+(f'{provaveis} possíveis correspondências. ' if provaveis else '')
                reason+=('Veja Produtos encontrados.' if reason else 'Sem opção compatível.')+' '+' / '.join(dict.fromkeys(errors.values()))
            if not blocked:
                for a in extras(offers,errors,best):
                    c=a['c']
                    n=prox[sug]
                    tipo='OUTRA MARCA' if a['grade']=='OUTRA MARCA' else 'CONFIRMAR SALDO'
                    add(sug,[p[0],p[2],c['name'],a['site'],c['brand'],p[4],c['code'],a['unit'],p[7],f'=ROUND(H{n}*I{n}+U{n},2)',a['status'],tipo,c['url'],a['pay'],a['parts'],a['value'],a['condition'],now,'Somente consulta • fora do total semanal. '+a['grade']+' • '+a['notes'],None,a['freight']],(10,))
                    sug.cell(n,12).fill=fill('FFE598')
                    if not best:reason='Veja Sugestões de compra para conferir saldo ou outra marca.'
        else:add(log,[now.date(),now.time(),p[2],None,'Cadastro',None,'Pendente',err,None,p[0]])
        if p[16]:status='COMPRA PARCIAL'
        elif err:status='PENDENTE'
        elif best and not blocked:status='AGUARDANDO COMPRA'
        elif any(a['grade'] in ('EXATO','PROVÁVEL','OUTRA MARCA') and a['status']!='Indisponível' for a in offers):status='ENCONTRADO'
        elif len(answered)==len(sites):status='INDISPONÍVEL'
        else:status='PENDENTE'
        if reason:add(pend,[p[0],p[2],p[5] or p[6],p[7],reason,', '.join(answered),None if err else now,proxima(now),status,dup or p[11]])
        definir_status(req,i,status)
        req.cell(i,15).value=None if err else now
        req.cell(i,15).number_format='dd/mm/yyyy hh:mm'
        req.cell(i,16).value=dup or None
        if dup:req.cell(i,16).data_type='s'
    semanal(w,now)

def executar(mode):
    ROOT.mkdir(parents=True,exist_ok=True)
    os.chdir(ROOT)
    logging.basicConfig(filename='execucoes.log',encoding='utf8',level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    with open('.lock','a+b') as lock:
        lock.seek(0)
        try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            logging.error('Execução simultânea impedida')
            return 2
        mark=Path('em_execucao')
        if mark.exists():logging.warning('Interrupção anterior detectada %s',mark.read_text())
        Path('parar').unlink(missing_ok=True)
        mark.write_text(str(agora())+' '+mode)
        logging.info('INÍCIO %s',mode)
        try:
            if FILE.with_name('~$'+FILE.name).exists():raise PermissionError('Feche o Excel')
            old=FILE.read_bytes()
            w=load_workbook(BytesIO(old))
            atualizar(w,mode)
            if Path('parar').exists():raise InterruptedError()
            save(w,FILE,old)
            if mode=='relatorio':
                Path(cfg['relatorios']).mkdir(parents=True,exist_ok=True)
                shutil.copy2(FILE,Path(cfg['relatorios'])/agora().strftime('Semana-%Y-%m-%d-%H%M%S.xlsx'))
            logging.info('FIM %s • gravação verificada',mode)
            print('Gravado. Confira Registro de execuções e Pedidos pendentes.')
            return 0
        except InterruptedError:
            logging.warning('Parada solicitada • sem gravar')
            return 3
        except Exception:
            logging.exception('FALHA %s',mode)
            print('Falha. Confira execucoes.log.')
            return 1
        finally:
            mark.unlink(missing_ok=True)
            Path('parar').unlink(missing_ok=True)
if __name__=='__main__':
    from preparar import iniciar
    iniciar()
    sys.exit(executar(sys.argv[1] if len(sys.argv)>1 else 'manual'))


