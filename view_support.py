"""Inject the shared counter without changing the static hosting or GA4 setup."""
import html,json,re,shutil
def apply_views(root,data):
 config=json.loads((root/'site-config.json').read_text()).get('views',{})
 if not config.get('enabled'): return
 out=root/'dist';slugs={a['slug'] for a in data}
 endpoint=config['endpoint'];key=config['publishable_key']
 if not endpoint.startswith('https://') or not key.startswith('sb_publishable_'): raise ValueError('Invalid public counter configuration')
 shutil.copy2(root/'views/counter.js',out/'views.js')
 (out/'view-articles.json').write_text(json.dumps({'slugs':sorted(slugs)},ensure_ascii=False))
 def label(slug,block=False):
  tag='p' if block else 'span'
  return f'<{tag} class="view-count" data-nosnippet data-view-slug="{slug}">조회수 —</{tag}>'
 for file in out.rglob('*.html'):
  s=file.read_text()
  # A card contains a heading and its own canonical article href.
  def card(m):
   opening,inner=m.group(1),m.group(2)
   href=re.search(r'href="([^"]+)"',opening)
   if not href:return m.group(0)
   slug=href.group(1).strip('/').removesuffix('/index.html')
   if slug not in slugs:return m.group(0)
   return opening+inner.replace('</h3>','</h3>'+label(slug),1)+'</a>'
  s=re.sub(r'(<a\b[^>]*class="card"[^>]*>)(.*?)</a>',card,s,flags=re.S)
  # Category lists use plain links instead of home cards.
  if '<ul class="category-list">' in s:
   for slug in slugs:
    s=re.sub(r'(<li><a href="/'+re.escape(slug)+r'/">.*?</a>)',lambda m:m.group(1)+label(slug),s)
  article=file.parent.name if file.name=='index.html' else ''
  if article in slugs:s=s.replace('</h1>','</h1>'+label(article,True),1)
  if 'data-view-slug=' in s:
   tag='<script defer src="/views.js" data-endpoint="'+html.escape(endpoint,quote=True)+'" data-key="'+html.escape(key,quote=True)+'"'
   if article in slugs:tag+=' data-article-slug="'+article+'"'
   s=s.replace('</body>',tag+'></script></body>')
   s=s.replace('</head>','<style>.view-count{display:block;color:#666;font-size:13px;font-weight:400;line-height:1.6;margin:6px 0 12px}.card .view-count{margin:4px 0 8px}</style></head>')
  if file.name=='privacy.html':
   notice='<section><h2>공개 누적 조회수</h2><p>글 목록과 본문에 도입 이후 누적 조회수를 표시합니다. 쿠키나 기기에 저장하는 식별자 없이 글 주소와 누적 횟수를 Supabase에 보관합니다. 같은 접속 환경의 1분 이내 반복 요청을 줄이기 위해 서버에서 접속 주소를 일방향 HMAC 값으로 처리하며, 이 임시 값은 최대 1분 후 만료되고 다음 집계 요청 때 삭제됩니다. 원래 접속 주소를 조회수 테이블에 저장하지 않습니다. Supabase는 요청 처리 과정에서 서비스 접속 로그를 처리할 수 있습니다.</p><p>조회수는 방문자 수가 아니며 반복 방문, 공유 네트워크, 자동 접속 차단 및 통신 오류의 영향을 받습니다. GA4와 집계 기준이 달라 수치가 일치하지 않을 수 있습니다. 저장소가 일시정지되거나 통신에 실패하면 조회수가 표시되지 않을 수 있습니다.</p><p><a href="https://supabase.com/privacy" target="_blank" rel="noopener noreferrer">Supabase 개인정보처리방침</a></p></section>'
   s=s.replace('</article>',notice+'</article>',1)
  file.write_text(s)

