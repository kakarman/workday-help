const fs=require('fs'),vm=require('vm'),assert=require('assert');
const code=fs.readFileSync(require('path').join(__dirname,'../analytics/analytics.js'),'utf8');
function run(initial,restricted=false,referrer='',dnt=false){
 const appended=[],nodes=new Map(),store={};if(initial)store['workday-analytics-consent-v1']=JSON.stringify({choice:initial,at:Date.now()});
 const element=tag=>({tag,children:[],setAttribute(){},append(...x){this.children.push(...x)},remove(){nodes.delete(this.id)}});
 const document={referrer,currentScript:{dataset:{measurementId:'G-TEST123456',trackPage:'true',pagePath:'/sample-guide/',pageTitle:'Sample'}},title:'Sample',head:{append(x){appended.push(x)}},body:{append(x){nodes.set(x.id,x)}},querySelectorAll(){return[]},getElementById(id){return nodes.get(id)},createElement:element};
 const window={};vm.runInNewContext(code,{document,window,navigator:{globalPrivacyControl:restricted,doNotTrack:dnt?'1':'0'},location:{origin:'https://example.test',pathname:'/sample-guide/'},localStorage:{getItem:k=>store[k],setItem:(k,v)=>store[k]=v},Date,JSON,URL,encodeURIComponent});
 return{appended,nodes,window,store};
}
let x=run();assert.equal(x.appended.length,0);let box=x.nodes.get('analytics-choice');assert(box);let buttons=box.children[1].children;buttons[0].onclick();assert.equal(x.appended.length,0);assert.equal(JSON.parse(x.store['workday-analytics-consent-v1']).choice,'denied');
x=run();box=x.nodes.get('analytics-choice');box.children[1].children[1].onclick();assert.equal(x.appended.length,1);assert(x.appended[0].src.startsWith('https://www.googletagmanager.com/'));let events=x.window.dataLayer.filter(a=>a[0]==='event'&&a[1]==='page_view');assert.equal(events.length,1);assert.equal(events[0][2].page_location,'https://example.test/sample-guide/');
x=run('denied');assert.equal(x.appended.length,0);assert.equal(x.nodes.size,0);
x=run('granted');assert.equal(x.appended.length,1);
x=run('granted',true);assert.equal(x.appended.length,0);
console.log('PASS: no collection before consent/after rejection; opt-in sends one page view; tracking preference respected');

// Verify referral attribution is retained without leaking private URL components.
for(const [input,expected] of [
 ['https://www.google.com/search?q=private-query#secret','https://www.google.com/'],
 ['https://search.naver.com/search.naver?query=private-query','https://search.naver.com/'],
 ['https://brunch.co.kr/@writer/10?email=private@example.com','https://brunch.co.kr/'],
 ['https://user:password@news.example.com/private/path?token=secret#private','https://news.example.com/'],
 ['https://example.test/?email=private@example.com',''],
 ['', ''],['not a URL',''],['javascript:alert(1)','']
]){
 const test=run('granted',false,input);
 const view=test.window.dataLayer.find(a=>a[0]==='event'&&a[1]==='page_view')[2];
 const config=test.window.dataLayer.find(a=>a[0]==='config')[2];
 const defaults=test.window.dataLayer.find(a=>a[0]==='set')[1];
 for(const value of [view,config,defaults]){
  assert.equal(value.page_referrer,expected);
  assert.equal(value.page_location,'https://example.test/sample-guide/');
 }
}
x=run(undefined,false,'https://www.google.com/search?q=private');assert.equal(x.appended.length,0);assert.equal(x.window.dataLayer,undefined);
x=run('denied',false,'https://www.google.com/search?q=private');assert.equal(x.appended.length,0);
x=run('granted',false,'https://www.google.com/',true);assert.equal(x.appended.length,0);
console.log('PASS: referral site retained in set/config/event; sensitive URL parts excluded; missing/internal referrers safe; consent and DNT preserved');
