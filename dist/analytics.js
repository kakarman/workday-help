/* Site-wide GA4 page views with privacy opt-out and DNT/GPC respect. */
(()=>{
 'use strict';
 const script=document.currentScript;
 if(!script)return;
 const id=script.dataset.measurementId||'';
 if(!/^G-[A-Z0-9]{6,}$/.test(id))return;
 const key='workday-analytics-consent-v1';
 const ttl=90*24*60*60*1000;
 const track=script.dataset.trackPage==='true';
 const pagePath=script.dataset.pagePath||location.pathname;
 if(!/^\/(?:[a-z0-9-]+\/?)?$/.test(pagePath)&&track)return;
 // Preserve the referring site without exposing its path, query, fragment or credentials.
 function referralOrigin(){
  try{
   const ref=new URL(document.referrer||'');
   if(!['https:','http:'].includes(ref.protocol)||ref.origin===location.origin)return '';
   return ref.origin+'/';
  }catch(_){return '';}
 }
 const pageContext={page_location:location.origin+pagePath,page_referrer:referralOrigin()};
 let initialized=false,viewSent=false,consent='';
 try{const x=JSON.parse(localStorage.getItem(key)||'null');if(x&&Date.now()-x.at<ttl)consent=x.choice;}catch(_){/* Ignore storage errors. */}
 const restricted=navigator.globalPrivacyControl===true||navigator.doNotTrack==='1';
 function save(choice){consent=choice;try{localStorage.setItem(key,JSON.stringify({choice,at:Date.now()}));}catch(_){} }
 function setup(){
  if(initialized||restricted)return;initialized=true;
  window.dataLayer=window.dataLayer||[];
  window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
  window.gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
  window.gtag('set',pageContext);
  const external=document.createElement('script');external.async=true;external.src='https://www.googletagmanager.com/gtag/js?id='+encodeURIComponent(id);document.head.append(external);
  window.gtag('js',new Date());
  window.gtag('config',id,{send_page_view:false,allow_google_signals:false,allow_ad_personalization_signals:false,cookie_domain:'none',cookie_expires:90*24*60*60,...pageContext});
 }
 function activate(){
  if(restricted)return;
  setup();window['ga-disable-'+id]=false;
  window.gtag('consent','update',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
  if(track&&!viewSent){viewSent=true;window.gtag('event','page_view',{send_to:id,page_title:script.dataset.pageTitle||document.title,...pageContext});}
 }
 function refuse(){
  save('denied');window['ga-disable-'+id]=true;
  if(window.gtag)window.gtag('consent','update',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
 }
 function close(){const x=document.getElementById('analytics-choice');if(x)x.remove();}
 function choose(){
  close();if(restricted)return;
  const box=document.createElement('aside');box.id='analytics-choice';box.className='analytics-choice';box.setAttribute('aria-label','방문 통계 설정');
  const text=document.createElement('p');text.textContent='Google Analytics 방문 통계 사용 여부를 선택할 수 있어요. 거부해도 모든 글을 읽을 수 있어요.';
  const actions=document.createElement('div');
  const deny=document.createElement('button');deny.type='button';deny.textContent='거부';deny.onclick=()=>{refuse();close();};
  const allow=document.createElement('button');allow.type='button';allow.textContent='허용';allow.onclick=()=>{save('granted');if(track)activate();close();};
  const link=document.createElement('a');link.href='/privacy';link.textContent='개인정보 안내';
  actions.append(deny,allow,link);box.append(text,actions);document.body.append(box);
 }
 document.querySelectorAll('[data-analytics-preferences]').forEach(button=>button.addEventListener('click',()=>{choose();}));
 if(restricted||consent==='denied'){window['ga-disable-'+id]=true;return;}
 if(track)activate();
})();
