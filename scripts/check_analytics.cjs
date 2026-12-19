const fs=require('fs'),vm=require('vm'),assert=require('assert');
const code=fs.readFileSync(require('path').join(__dirname,'../analytics/analytics.js'),'utf8');
function run(initial,restricted=false,referrer='',dnt=false,opts={}){
 const appended=[],nodes=new Map(),store={},prefButtons=[];
 if(initial)store['workday-analytics-consent-v1']=JSON.stringify({choice:initial,at:Date.now()});
 const element=tag=>({tag,children:[],setAttribute(){},append(...x){this.children.push(...x)},remove(){nodes.delete(this.id)}});
 const pagePath=opts.pagePath||'/sample-guide/';
 const origin=opts.origin||'https://workday-help.vercel.app';
 const trackPage=opts.trackPage===undefined?'true':opts.trackPage;
 if(opts.withPrefsButton)prefButtons.push({listeners:{},addEventListener(ev,fn){this.listeners[ev]=fn;}});
 const document={referrer,currentScript:{dataset:{measurementId:'G-TEST123456',trackPage,pagePath,pageTitle:opts.pageTitle||'Sample'}},title:'Sample',head:{append(x){appended.push(x)}},body:{append(x){nodes.set(x.id,x)}},querySelectorAll(sel){return sel==='[data-analytics-preferences]'?prefButtons:[]},getElementById(id){return nodes.get(id)},createElement:element};
 const window={};vm.runInNewContext(code,{document,window,navigator:{globalPrivacyControl:restricted,doNotTrack:dnt?'1':'0'},location:{origin,pathname:pagePath},localStorage:{getItem:k=>store[k],setItem:(k,v)=>store[k]=v},Date,JSON,URL,encodeURIComponent});
 return{appended,nodes,window,store,prefButtons};
}
// Default visit on home and article pages loads gtag and sends one page_view automatically with no banner.
for(const pagePath of ['/','/sample-guide/','/about']){
 const x=run(undefined,false,'',false,{pagePath});
 assert.equal(x.nodes.size,0);
 assert.equal(x.appended.length,1);
 assert.equal(x.appended[0].src,'https://www.googletagmanager.com/gtag/js?id=G-TEST123456');
 const events=x.window.dataLayer.filter(a=>a[0]==='event'&&a[1]==='page_view');
 assert.equal(events.length,1);
 assert.equal(events[0][2].page_location,'https://workday-help.vercel.app'+pagePath);
}
// Privacy page (trackPage=false) does not load gtag, and preferences button allows opt-out/opt-in.
let x=run(undefined,false,'',false,{pagePath:'/privacy',trackPage:'false',withPrefsButton:true});
assert.equal(x.appended.length,0);
assert.equal(x.nodes.size,0);
x.prefButtons[0].listeners.click();
let box=x.nodes.get('analytics-choice');
assert(box);
box.children[1].children[0].onclick();
assert.equal(JSON.parse(x.store['workday-analytics-consent-v1']).choice,'denied');
assert.equal(x.window['ga-disable-G-TEST123456'],true);
assert.equal(x.appended.length,0);
x.prefButtons[0].listeners.click();
box=x.nodes.get('analytics-choice');
box.children[1].children[1].onclick();
assert.equal(JSON.parse(x.store['workday-analytics-consent-v1']).choice,'granted');
assert.equal(x.appended.length,0);
// Prior opt-out, GPC, and DNT prevent loading gtag or sending data.
x=run('denied');assert.equal(x.appended.length,0);assert.equal(x.window.dataLayer,undefined);assert.equal(x.window['ga-disable-G-TEST123456'],true);
x=run('granted');assert.equal(x.appended.length,1);
x=run(undefined,true);assert.equal(x.appended.length,0);assert.equal(x.window.dataLayer,undefined);
x=run('granted',true);assert.equal(x.appended.length,0);assert.equal(x.window.dataLayer,undefined);
console.log('PASS: automatic GA4 page_view on home/articles without banner; opt-out and tracking preferences respected');

// Verify referral attribution is retained without leaking private URL components.
for(const [input,expected] of [
 ['https://www.google.com/search?q=private-query#secret','https://www.google.com/'],
 ['https://search.naver.com/search.naver?query=private-query','https://search.naver.com/'],
 ['https://brunch.co.kr/@writer/10?email=private@example.com','https://brunch.co.kr/'],
 ['https://user:password@news.example.com/private/path?token=secret#private','https://news.example.com/'],
 ['https://workday-help.vercel.app/?email=private@example.com',''],
 ['', ''],['not a URL',''],['javascript:alert(1)','']
]){
 const test=run(undefined,false,input);
 const view=test.window.dataLayer.find(a=>a[0]==='event'&&a[1]==='page_view')[2];
 const config=test.window.dataLayer.find(a=>a[0]==='config')[2];
 const defaults=test.window.dataLayer.find(a=>a[0]==='set')[1];
 for(const value of [view,config,defaults]){
  assert.equal(value.page_referrer,expected);
  assert.equal(value.page_location,'https://workday-help.vercel.app/sample-guide/');
 }
}
x=run('denied',false,'https://www.google.com/search?q=private');assert.equal(x.appended.length,0);assert.equal(x.window.dataLayer,undefined);
x=run(undefined,false,'https://www.google.com/',true);assert.equal(x.appended.length,0);assert.equal(x.window.dataLayer,undefined);
console.log('PASS: referral site retained in set/config/event; sensitive URL parts excluded; missing/internal referrers safe; opt-out and DNT preserved');
