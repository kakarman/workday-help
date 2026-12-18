"""Live API checks; uses only the public key from site-config.json."""
import json,subprocess,concurrent.futures
from pathlib import Path
c=json.loads(Path('site-config.json').read_text());v=c['views']
def call(method='GET',slug=None,origin=None,key=None):
 cmd=['curl','--fail-with-body','-sS','--max-time','30','-w','\\n%{http_code}',v['endpoint'],'-X',method,'-H','Origin: '+(origin or c['origin']),'-H','apikey: '+(key or v['publishable_key']),'-H','Content-Type: application/json']
 if method=='POST':cmd+=['--data',json.dumps({'slug':slug})]
 p=subprocess.run(cmd,capture_output=True,text=True)
 body,_,status=p.stdout.rpartition('\n')
 return int(status or 0),json.loads(body) if body else {'error':p.stderr}
assert call(origin='https://example.com')[0]==403
assert call(key='invalid')[0]==401
assert call('POST','not-a-published-article')[0]==404
assert call('OPTIONS')[0]==204
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 results=list(pool.map(lambda _:call('POST','excel-leading-zero'),range(4)))
assert all(status==200 for status,_ in results),results
totals={data['views'] for _,data in results}
assert len(totals)==1,results
status,data=call();assert status==200
assert data['counts']['excel-leading-zero']==results[0][1]['views']
print('PASS: origin/key/slug restrictions, CORS preflight, concurrent requests deduplicate, independent GET matches stored count')
print('Verified article count:',data['counts']['excel-leading-zero'])

