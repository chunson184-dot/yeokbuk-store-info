/* Consent required. Adapted from supplied collector.mjs; retries recheck consent. */
export function start({site,endpoint,consented}){
 if(typeof consented!=='function'||!consented())return ()=>{};
 const q=new URLSearchParams(location.search);
 const allowed=new Set(['chatgpt','chatgpt.com','gemini','gemini.google.com','claude','claude.ai','only_one_qa']);
 const raw=(q.get('utm_source')||'').toLowerCase();
 const utm=allowed.has(raw)?raw:raw?'other':'';
 let host='';try{host=new URL(document.referrer).hostname;}catch{}
 const hosts=new Set(['chatgpt.com','chat.openai.com','gemini.google.com','bard.google.com','claude.ai']);
 const pages=['cheonggukjang','bulbaek','lunch','family','lunchbox','location'];
 const pathname=location.pathname.replace(/^\/yeokbuk-store-info(?=\/|$)/,'').replace(/\/+$/,'');
 const seg=pathname.replace(/^\//,'').replace(/\.html$/,'');
 const page=pages.includes(seg)?seg:(!seg||seg==='index')?'home':'unknown';
 const base={site,page,session_id:crypto.randomUUID(),utm_source:utm,referrer_host:hosts.has(host)?host:host?'other':'',utm_campaign:/^(?:(?:test|qa)(?:[-_].*)?|ga4_transport_probe)$/i.test(q.get('utm_campaign')||'')?'test':'',consent:true};
 let active=true;
 async function send(type){const body=JSON.stringify({...base,type,event_id:crypto.randomUUID()});for(let i=0;i<2;i++){if(!active||!consented())return false;try{const r=await fetch(endpoint,{method:'POST',body,headers:{'Content-Type':'text/plain'},keepalive:true,credentials:'omit',referrerPolicy:'no-referrer'});if(r.ok)return true;if(r.status<500)return false;}catch{}}return false;}
 const arrival=send('arrival');
 async function click(e){const a=e.target.closest?.('a[href]');if(!a||!active||!consented())return;let u;try{u=new URL(a.href);}catch{return;}const h=u.hostname;let t=u.protocol==='tel:'?'call_click':h==='booking.naver.com'?'reservation_click':['naver.me','map.naver.com','place.naver.com','m.place.naver.com'].includes(h)?'naver_click':h==='map.kakao.com'||(h==='www.google.com'&&u.pathname.startsWith('/maps'))?'directions_click':null;if(t&&await arrival)await send(t);}
 document.addEventListener('click',click,true);
 return ()=>{active=false;document.removeEventListener('click',click,true);};
}
