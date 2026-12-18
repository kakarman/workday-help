"""Read short-lived Sites credentials from stdin; never write tokens to disk.
python scripts/source_access.py clone /workspace/sites/new-checkout
python scripts/source_access.py push
"""
import sys,json,subprocess,os,base64,pathlib
credential=json.loads(sys.stdin.readline());environment=os.environ.copy()
if credential.get('auth_mode')!='work_proxy':
 token=credential.get('token')
 if not token:raise SystemExit('Missing temporary credential')
 environment.update(GIT_CONFIG_COUNT='1',GIT_CONFIG_KEY_0='http.extraHeader',GIT_CONFIG_VALUE_0='Authorization: Basic '+base64.b64encode(('x-access-token:'+token).encode()).decode())
mode=sys.argv[1]
if mode=='clone':
 subprocess.run(['git','clone','--quiet','--branch',credential['branch'],credential['remote_url'],sys.argv[2]],env=environment,check=True)
elif mode=='push':
 subprocess.run(['git','push','--quiet',credential['remote_url'],'HEAD:'+credential['branch']],env=environment,check=True)
else:raise SystemExit('Use clone or push')
