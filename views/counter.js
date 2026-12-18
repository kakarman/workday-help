/* Shared aggregate counts. No cookie, localStorage ID, or GA4 dependency. */
(()=>{
 'use strict';
 const script=document.currentScript;
 if(!script||window.__workdayViewsStarted)return;
 window.__workdayViewsStarted=true;
 const endpoint=script.dataset.endpoint,key=script.dataset.key;
 const nodes=[...document.querySelectorAll('[data-view-slug]')];
 if(!nodes.length)return;
 const headers={apikey:key};
 const options={credentials:'omit',referrerPolicy:'no-referrer',mode:'cors',cache:'no-store'};
 function display(slug,total){
  if(!Number.isSafeInteger(total)||total<0)return;
  nodes.filter(n=>n.dataset.viewSlug===slug).forEach(n=>{
   n.textContent='조회 '+total.toLocaleString('ko-KR')+'회';
   n.title='도입 이후 누적 조회수 · 같은 접속 환경의 1분 이내 반복 조회는 합산하지 않아요. 방문자 수와는 달라요.';
  });
 }
 async function request(url,init={}){
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),8000);
  try{const response=await fetch(url,{...options,headers,signal:controller.signal,...init});
   if(!response.ok)throw Error('Views unavailable');
   return await response.json();
  }finally{clearTimeout(timer);}
 }
 const initialRead=request(endpoint).then(data=>{
  if(!data||!data.counts)return;
  nodes.forEach(n=>{const s=n.dataset.viewSlug;if(Object.hasOwn(data.counts,s))display(s,data.counts[s]);});
 }).catch(()=>{});
 const slug=script.dataset.articleSlug;
 if(!slug||navigator.webdriver||/bot|crawler|spider|headless/i.test(navigator.userAgent))return;
 let sent=false;
 async function record(){
  if(sent||document.visibilityState==='hidden')return;
  sent=true;document.removeEventListener('visibilitychange',record);
  try{
   const data=await request(endpoint,{method:'POST',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({slug})});
   display(slug,data.views);
  }catch(_){/* Leave existing count or an honest unavailable placeholder. */}
 }
 initialRead.finally(()=>{
  if(document.visibilityState==='hidden')document.addEventListener('visibilitychange',record);else record();
 });
})();
