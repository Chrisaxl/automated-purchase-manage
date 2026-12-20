import {readCards,searchUrl,selectTabs,belongsTo,searchVariants,money,productImage,productFit,candidates,remembered} from './catalog.mjs'
const status=document.querySelector('#status')
const [port,key]=location.hash.slice(1).split('/')
history.replaceState(null,'',location.pathname)
const sleep=n=>new Promise(r=>setTimeout(r,n))
async function request(data){
 const r=await fetch('http://127.0.0.1:'+Number(port)+'/'+key,{method:'POST',body:JSON.stringify(data),credentials:'omit'})
 if(!r.ok)throw Error()
 return r.json()
}
function inspectPage(){
 const body=document.body.innerText
 if(/verifique que você é humano|captcha|just a moment|acesso negado/i.test(body))return {error:'Bloqueio de acesso'}
 const cards=[...document.querySelectorAll('.product-card')].filter(c=>c.getClientRects().length)
 const details=cards.map(c=>({text:c.innerText.slice(0,800),url:c.querySelector('.product-card__name a[href]')?.href,
 max:c.querySelector('input[type=number]')?.max}))
 return {details,sign:/sair|minha conta|meus pedidos/i.test(body),empty:/nenhum produto|nenhum resultado|não encontramos|nenhum item|não foram encontrados|não encontrado|não há produtos|sua busca não|0 produtos encontrados/i.test(body),login:/faça login|entre para ver|identifique-se/i.test(body)}
}
function summarize(site, raw, term, query, saved) {
  const unique = new Map();
  for (const card of raw) {
    if (!card.name || !belongsTo(site, card.url)) continue;
    const key = JSON.stringify([card.url, card.code, card.name, card.pack]);
    const cents = money(card.price);
    const previous = unique.get(key);
    const image = productImage(site, card.image) || previous?.image;
    if (!previous || (!previous.cents && !previous.conflict)) {
      unique.set(key, { ...card, cents, image });
    } else if (cents && previous.cents !== cents) {
      unique.set(key, { ...card, cents: null, conflict: true, image });
    }
  }
  const inspected = [...unique.values()].map(card => ({ ...card, fit: productFit(card, term) }));
  const cards = inspected.filter(card => card.fit.status !== 'conflict');
  const rejected = inspected.filter(card => card.fit.status === 'conflict');
  const matches = candidates(cards, term);
  const confirmed = cards.filter(card => remembered(card, saved));
  const selected = confirmed.length === 1 ? confirmed[0] : null;
  if (selected) selected.quantity = saved.quantity;
  const score = selected?.cents ? 6 : selected ? 5 : matches.some(card => card.cents) ? 4
    : matches.length ? 3 : cards.some(card => card.cents) ? 2 : cards.length ? 1 : 0;
  return { query, cards, matches, selected, score, rejected,
    showAll: !matches.length || Boolean(selected && !matches.includes(selected)) };
}


function usable(site,tab){
 if(!tab || tab.incognito || !belongsTo(site,tab.pendingUrl||tab.url))return false
 const u=new URL(tab.pendingUrl||tab.url)
 return ['/', '/busca','/busca/'].includes(u.pathname) && !u.hash && !u.username && !u.password
}
async function navigate(site,id,query,expected){
 const tab=await chrome.tabs.get(id)
 if(!usable(site,tab)||(tab.pendingUrl||tab.url)!==expected)throw Error('Guia alterada')
 const url=searchUrl(site,query)
 if(tab.url===url&&!tab.pendingUrl)await chrome.tabs.reload(id)
 else await chrome.tabs.update(id,{url})
 return url
}
async function readSearch(id,url){
 const run=async func=>(await chrome.scripting.executeScript({target:{tabId:id},func}))[0].result
  for(let i=0;i<25;i++){
   await sleep(550)
   const tab=await chrome.tabs.get(id)
   if(tab.status!='complete'||tab.pendingUrl)continue
   if(!tab.url||tab.url.split('#')[0]!==url)return {error:'Redirecionamento ou sessão expirada'}
   const p=await run(inspectPage)
   if(p.error)return p
   const cards=await run(readCards)
   if(cards.length && ((cards.some(c=>c.price)&&p.sign)||i>=12)){
    return {sign:p.sign,cards:cards.slice(0,50).map(({name,code,brand,url,price,pack,min})=>{
     const d=p.details.find(x=>x.url===url)
     return {name,code,brand,url,price,pack,min,text:d?.text,max:d?.max}
    }),error:cards.some(c=>c.price)?'':'Sem preços • conferir sessão'}
   }
   if(i>=5&&p.empty&&!cards.length)return {error:'Sem resultados'}
   if(i>=9&&p.sign&&!p.login&&!cards.length)return {error:'Nenhum cartão reconhecido'}
   if(i>=5&&p.login)return {error:'Autenticação necessária'}
  }
  return {error:'Tempo excedido ou estrutura desconhecida'}

}
async function collect(site,job){
 const tabs=(await chrome.tabs.query({})).filter(t=>usable(site,t))
 const [tab]=selectTabs([site],tabs,-1)
 if(!tab)return {error:'Abra a página inicial ou a busca da distribuidora',tried:[]}
 const term=job.term||job.q
 const key='produto:'+term.toLocaleLowerCase('pt-BR')
 const saved=(await chrome.storage.local.get(key))[key]?.[site.host]
 const variants=searchVariants(term,saved)
 const [raw,brand]=term.split('|').map(x=>x.trim())
 const product=raw.replace(/(\d)\s+(mm|cm|ml|kg|m)\b/gi,'$1$2')
 const plain=product.normalize('NFD').replace(/\p{M}/gu,'')
 const base=plain.replace(/\b(?:alta|auta|auto)\s*fusao\b/ig,'auto fusao')
 const short=base.replace(/\b\d+(?:[.,]\d+)?(?:ml|mm|cm|kg|m|l)\b/gi,'').trim()
 const broad=base.replace(/auto fusao/ig,'fusao')
 const choices=[job.term&&job.q,saved?.query,base,variants[0],broad,short,...variants,plain]
 const seen=new Set()
 const queries=choices.filter(q=>{
  if(!q)return false
  const k=q.trim().toLowerCase().replace(/\s+/g,' ')
  if(!k||seen.has(k))return false
  seen.add(k)
  return true
 }).slice(0,7)
 const pool=new Map()

 const tried=[]
 let expected=tab.pendingUrl||tab.url
 let best=null,unknown=false
 for(const query of queries){
  if(tried.length)await request({ping:true})
  status.textContent=site.name+' • '+query
  expected=await navigate(site,tab.id,query,expected)
  tried.push(query)
  const data=await readSearch(tab.id,expected)
  if(data.error==='Nenhum cartão reconhecido'){unknown=true;continue}
  if(data.error==='Sem resultados')continue
  if(!data.sign||data.error?.includes('sessão')||(!data.cards&&data.error))return {...data,error:data.error||'Sessão não confirmada',tried}
  for(const card of data.cards){
   if(!card.name||!belongsTo(site,card.url))continue
   const id=JSON.stringify([card.url,card.code,card.name,card.pack])
   const prior=pool.get(id)
   if(!prior||(!prior.price&&!prior.conflict&&card.price))pool.set(id,card)
   else if(prior.price&&card.price&&money(prior.price)!==money(card.price)){
    prior.price='';prior.conflict=true
   }
  }
  const result=summarize(site,data.cards,term,query,saved)
  if(!best||result.score>best.score)best=result
  if(result.score>=(saved?6:4)&&(!brand||tried.includes(base)))break
 }
 if(!best&&unknown){
  // Uma única nova leitura da descrição sem marca em uma guia limpa.
  await request({ping:true})
  const retry=searchUrl(site,base)
  const tmp=await chrome.tabs.create({url:retry,active:false})
  tried.push(base)
  try{
   const data=await readSearch(tmp.id,retry)
   if(data.error||!data.sign)return {...data,error:data.error||'Sessão não confirmada',tried}
   const cards=data.cards.filter(c=>belongsTo(site,c.url)).map(c=>({...c,divergent:productFit(c,raw).status==='conflict'}))
   return {sign:true,cards,query:base,tried,reused:false}
  }finally{
   const t=await chrome.tabs.get(tmp.id).catch(()=>null)
   if(t&&!t.active&&(t.pendingUrl||t.url)===retry)await chrome.tabs.remove(tmp.id)
  }
 }
 if(!best)return {error:unknown?'Nenhum cartão reconhecido • conferir página':'Sem resultados',tried}
 if(best.query!==tried.at(-1))await navigate(site,tab.id,best.query,expected)
 const cards=[...pool.values()].map(c=>({...c,divergent:productFit(c,raw).status==='conflict'}))
 return {sign:true,cards,query:best.query,tried,reused:true,error:cards.some(c=>c.price)?'':'Sem preços • conferir sessão'}
}
try{
 let job=await request({})
 while(job.q){
  const site={name:job.nome,host:job.host}
  status.textContent='Consultando '+site.name+' • '+job.q
  const start=Date.now()
  const result=await collect(site,job).catch(()=>({error:'Falha de navegação'}))
  job=await request({...result,seconds:(Date.now()-start)/1000})
 }
 status.textContent='Consulta encerrada. Confira o registro de execuções.'
 window.close()
}catch{status.textContent='Conexão local indisponível. Confira o log do gestor.'}
