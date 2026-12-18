const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync('dist/views.js','utf8');
const tick=()=>new Promise(r=>setImmediate(r));
async function scenario({article=true,hidden=false,fail=false}={}){
 const node={dataset:{viewSlug:'excel-leading-zero'},textContent:'조회수 —'},calls=[],events=new Map();
 const document={currentScript:{dataset:{endpoint:'https://counter.test/',key:'sb_publishable_test',...(article?{articleSlug:'excel-leading-zero'}:{})}},visibilityState:hidden?'hidden':'visible',
 querySelectorAll:()=>[node],addEventListener:(name,fn)=>events.set(name,fn),removeEventListener:name=>events.delete(name)};
 const context={document,window:{},navigator:{userAgent:'Mozilla/5.0'},setTimeout,clearTimeout,AbortController,console,
 fetch:async(url,init)=>{calls.push(init);if(fail)throw Error('offline');return {ok:true,json:async()=>init.method==='POST'?{views:4}:{counts:{'excel-leading-zero':3}}};}};
 vm.runInNewContext(source,context);await tick();await tick();
 return {node,calls,document,context,events};
}
(async()=>{
 let x=await scenario({article:false});assert.equal(x.calls.length,1);assert.equal(x.node.textContent,'조회 3회');
 x=await scenario();assert.equal(x.calls.filter(x=>x.method==='POST').length,1);assert.equal(x.node.textContent,'조회 4회');
 vm.runInNewContext(source,x.context);await tick();assert.equal(x.calls.filter(x=>x.method==='POST').length,1);
 x=await scenario({hidden:true});assert.equal(x.calls.length,1);x.document.visibilityState='visible';x.events.get('visibilitychange')();await tick();assert.equal(x.calls.filter(x=>x.method==='POST').length,1);
 x=await scenario({fail:true});assert.equal(x.node.textContent,'조회수 —');
 console.log('PASS: list reads only, article sends once, duplicate script prevented, hidden tab deferred, failure never fabricates zero');
})().catch(e=>{console.error(e);process.exit(1);});

