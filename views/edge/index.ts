// Public aggregate counter. Service credentials stay in Supabase runtime only.
const ORIGIN='https://workday-help-kgs.faircarrot2.chatgpt.site';
const FALLBACK=["excel-leading-zero","excel-csv-encoding","chrome-download-folder","chrome-popup","chrome-notifications","excel-cell-line-break","excel-print-without-cutoff","windows-show-file-extensions","word-save-as-pdf","outlook-attachment-or-link","windows-screenshot-save-location"];
let registry=new Set(FALLBACK),registryAt=0;
async function slugs(){
 if(Date.now()-registryAt<300000)return registry;
 try{
  const res=await fetch(ORIGIN+'/view-articles.json',{signal:AbortSignal.timeout(5000)});
  if(res.ok){
   const data=await res.json();
   if(Array.isArray(data.slugs)&&data.slugs.length&&data.slugs.length<=5000&&data.slugs.every(s=>typeof s==='string'&&/^[a-z0-9]+(-[a-z0-9]+)*$/.test(s)&&s.length<=120)){
    registry=new Set(data.slugs);registryAt=Date.now();
   }
  }
 }catch{}
 return registry;
}
function envKey(variable,legacy){
 try{const obj=JSON.parse(Deno.env.get(variable)||'{}');if(obj.default)return obj.default;}catch{}
 return legacy?Deno.env.get(legacy):undefined;
}
export async function handler(req){
 const origin=req.headers.get('origin');
 const headers={'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','Vary':'Origin','X-Content-Type-Options':'nosniff'};
 if(origin===ORIGIN){
  headers['Access-Control-Allow-Origin']=ORIGIN;
  headers['Access-Control-Allow-Headers']='apikey, content-type';
  headers['Access-Control-Allow-Methods']='GET, POST, OPTIONS';
  headers['Access-Control-Max-Age']='3600';
 }
 const respond=(data,status=200)=>new Response(JSON.stringify(data),{status,headers});
 if(origin!==ORIGIN)return respond({error:'Origin not allowed'},403);
 if(req.method==='OPTIONS')return new Response(null,{status:204,headers});
 if(!['GET','POST'].includes(req.method))return respond({error:'Method not allowed'},405);
 const publicKey=envKey('SUPABASE_PUBLISHABLE_KEYS');
 if(!publicKey||req.headers.get('apikey')!==publicKey)return respond({error:'Invalid API key'},401);
 const backendKey=envKey('SUPABASE_SECRET_KEYS','SUPABASE_SERVICE_ROLE_KEY'),base=Deno.env.get('SUPABASE_URL');
 if(!backendKey||!base)return respond({error:'Counter unavailable'},503);
 const dbHeaders={apikey:backendKey,'Content-Type':'application/json'};
 if(backendKey.startsWith('eyJ'))dbHeaders['Authorization']='Bearer '+backendKey;
 async function db(path,init={}){
  const r=await fetch(base+'/rest/v1/'+path,{headers:dbHeaders,signal:AbortSignal.timeout(8000),...init});
  if(!r.ok)throw Error('Counter database unavailable');
  return r.json();
 }
 try{
  const allowed=await slugs();
  if(req.method==='GET'){
   const slug=new URL(req.url).searchParams.get('slug');
   if(slug&&!allowed.has(slug))return respond({error:'Unknown article'},404);
   const rows=await db('article_views?select=slug,views&limit=5000'+(slug?'&slug=eq.'+encodeURIComponent(slug):''));
   const counts=Object.fromEntries([...allowed].filter(s=>!slug||s===slug).map(s=>[s,0]));
   for(const row of rows)if(allowed.has(row.slug))counts[row.slug]=Number(row.views);
   return respond({counts});
  }
  const length=Number(req.headers.get('content-length')||0);
  if(length>256)return respond({error:'Body too large'},413);
  const body=await req.text();
  if(body.length>256)return respond({error:'Body too large'},413);
  let value;try{value=JSON.parse(body);}catch{return respond({error:'Invalid JSON'},400);}
  const slug=value?.slug;
  if(typeof slug!=='string'||!allowed.has(slug))return respond({error:'Unknown article'},404);
  if(/bot|crawler|spider|headless/i.test(req.headers.get('user-agent')||''))return respond({error:'Automated view excluded'},403);
  const ip=(req.headers.get('x-forwarded-for')||req.headers.get('cf-connecting-ip')||'').split(',')[0].trim();
  if(!ip)return respond({error:'Client address unavailable'},503);
  const secret=await crypto.subtle.importKey('raw',new TextEncoder().encode(backendKey),{name:'HMAC',hash:'SHA-256'},false,['sign']);
  const message=ip+'|'+slug;
  const hash=await crypto.subtle.sign('HMAC',secret,new TextEncoder().encode(message));
  const bucket=Array.from(new Uint8Array(hash)).map(x=>x.toString(16).padStart(2,'0')).join('');
  const views=Number(await db('rpc/record_article_view',{method:'POST',body:JSON.stringify({p_slug:slug,p_bucket:bucket})}));
  return respond({slug,views});
 }catch{return respond({error:'Counter temporarily unavailable'},503);}
}
Deno.serve(handler);

