"""Static metadata and dormant monetization. No third-party request by default."""
import html,json,re,datetime,xml.etree.ElementTree as ET
from email.utils import format_datetime
from urllib.parse import urlsplit
from identity_support import graph as identity_graph,prepare_identity
from enhancements import CATEGORIES,published_at,public_path

def escaped(v):return html.escape(str(v),quote=True)
def structured(v):return json.dumps(v,ensure_ascii=False).replace('<','\\u003c')
def metadata(origin,path,title,desc,public,article=None,identity=None,listing=None):
 url=origin+path
 graph=identity_graph(origin,path,title,desc,identity,article,listing)
 tags=f'<link rel="canonical" href="{escaped(url)}"><meta name="robots" content="'+('index,follow,max-image-preview:large' if public else 'noindex,follow')+'">'
 for prop,value in [('og:type','article' if article else 'website'),('og:title',title),('og:description',desc),('og:url',url),('og:locale','ko_KR'),('og:site_name','일하다 막힐 때')]:tags+=f'<meta property="{prop}" content="{escaped(value)}">'
 image_url=origin+'/'+(article.get('share_image','assets/header-guide.png') if article else 'assets/header-guide.png')
 tags+='<meta property="og:image" content="'+escaped(image_url)+'"><meta property="og:image:alt" content="일하다 막힐 때 — 직장인 업무 가이드"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="'+escaped(image_url)+'">'
 tags+='<link rel="alternate" type="application/rss+xml" title="일하다 막힐 때 RSS" href="'+escaped(origin+'/rss.xml')+'">'
 tags+='<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="96x96" href="/favicon.png"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"><link rel="describedby" type="text/plain" href="/llms.txt">'
 tags+='<script type="application/ld+json">'+structured({'@context':'https://schema.org','@graph':graph})+'</script>'
 return tags

def affiliate(config,slug):
 links=config.get('affiliate_links',{}).get(slug,[])
 if not links:return ''
 items=''
 for item in links:
  u=urlsplit(item['url'])
  if u.scheme!='https' or u.hostname not in ('link.coupang.com','www.coupang.com','coupa.ng'):raise ValueError('Unsupported affiliate URL')
  items+='<li><a rel="sponsored nofollow noopener" href="'+escaped(item['url'])+'">'+escaped(item['label'])+'</a></li>'
 return '<aside class="affiliate"><h2>관련 상품 참고</h2><p>이 글에는 쿠팡 파트너스 제휴 링크가 포함되어 있으며, 이를 통해 일정액의 수수료를 제공받을 수 있습니다.</p><ul>'+items+'</ul></aside>'

def ad(config,placement):
 ads=config['ads']
 if not ads['enabled']:return ''
 pub=ads['publisher_id'];slot=ads['slots'][placement]
 if not re.fullmatch(r'pub-\d{16}',pub) or not re.fullmatch(r'\d+',slot):raise ValueError('Real publisher and slot IDs required')
 return f'<aside class="ad-slot" aria-label="광고"><span>광고</span><ins class="adsbygoogle" style="display:block" data-ad-client="ca-{pub}" data-ad-slot="{slot}" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></aside>'

def apply(root,data):
 config=json.loads((root/'site-config.json').read_text());origin=config['origin'].rstrip('/');public=config['public_indexing'];out=root/'dist'
 if urlsplit(origin).scheme!='https' or urlsplit(origin).path:raise ValueError('HTTPS origin without path required')
 identity=json.loads((root/'content/site-identity.json').read_text())
 prepare_identity(root,data,identity,origin)
 articles={x['slug']:x for x in data};urls=[]
 for file in sorted(out.rglob('*.html')):
  rel=file.relative_to(out).as_posix();path=public_path(rel)
  article=articles.get(rel.split('/')[0]) if rel.endswith('/index.html') else None
  source=file.read_text();title=html.unescape(re.search(r'<title>(.*?)</title>',source).group(1)).replace(' · 일하다 막힐 때','')
  if rel=='index.html':
   title='신입 직장인 엑셀·파일·문서·메일·브라우저 업무 가이드';source=re.sub(r'<title>.*?</title>','<title>'+title+' · 일하다 막힐 때</title>',source)
  desc=html.unescape(re.search(r'<meta name="description" content="(.*?)">',source).group(1))
  source=re.sub(r'<meta name="robots"[^>]*>','',source)
  listing=None
  if path=='/':listing=sorted(data,key=published_at,reverse=True)
  for category,(slug,_) in CATEGORIES.items():
   if path=='/'+slug+'/':listing=sorted([a for a in data if a['category']==category],key=published_at,reverse=True)
  tags=metadata(origin,path,title,desc,public,article,identity,listing)
  if rel=='index.html':
   for provider,key in [('google','google-site-verification'),('naver','naver-site-verification')]:
    if config['verification'][provider]:tags+=f'<meta name="{key}" content="{escaped(config["verification"][provider])}">'
  if article:
   # A visible concise answer and anchor-based table of contents.
   summary='<aside class="quick-answer"><strong>먼저 이렇게 해보세요</strong><p>'+escaped(article.get('summary',article['description']))+'</p></aside>'
   toc='<nav class="toc" aria-label="이 글의 해결 순서"><strong>해결 순서</strong><ol>'
   for i,section in enumerate(article['sections']):
    toc+=f'<li><a href="#step-{i+1}">{escaped(section["title"])}</a></li>'
   toc+='</ol></nav>'
   source=source.replace('<section class="problem">',summary+toc+'<section class="problem">',1)
   n=[0]
   def anchor(m):n[0]+=1;return f'<section class="method" id="step-{n[0]}">'
   source=re.sub('<section class="method">',anchor,source)
   source=source.replace('<section class="result">',ad(config,'after_methods')+'<section class="result">',1)
   source=source.replace('<h2>함께 보면 좋은 가이드</h2>',affiliate(config,article['slug'])+ad(config,'article_end')+'<h2>함께 보면 좋은 가이드</h2>',1)
  if config['ads']['enabled']:
   pub=config['ads']['publisher_id']
   if not re.fullmatch(r'pub-\d{16}',pub):raise ValueError('Invalid publisher ID')
   tags+=f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-{pub}" crossorigin="anonymous"></script>'
  file.write_text(source.replace('</head>',tags+'</head>'))
  if public:urls.append((origin+path,article))
 # Private review pages remain excluded; public build generates the actual feed.
 ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns);site=ET.Element('{'+ns+'}urlset')
 for url,a in sorted(urls,key=lambda item:item[0]):
  item=ET.SubElement(site,'{'+ns+'}url');ET.SubElement(item,'{'+ns+'}loc').text=url
  if a:ET.SubElement(item,'{'+ns+'}lastmod').text=a.get('modified_at',a['published_at'])
 ET.ElementTree(site).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
 (out/'robots.txt').write_text('User-agent: *\nAllow: /\n'+('Sitemap: '+origin+'/sitemap.xml\n' if public else '# Private review build: HTML noindex; do not submit sitemap yet.\n'))
 rss=ET.Element('rss',version='2.0');channel=ET.SubElement(rss,'channel')
 for k,v in [('title','일하다 막힐 때'),('link',origin+'/'),('description','직장인의 디지털 사용 설명서'),('language','ko-KR')]:ET.SubElement(channel,k).text=v
 if public:
  for a in sorted(data,key=published_at,reverse=True):
   item=ET.SubElement(channel,'item')
   for k,v in [('title',a['title']),('link',origin+'/'+a['slug']+'/'),('guid',origin+'/'+a['slug']+'/'),('description',a['description'])]:ET.SubElement(item,k).text=v
   ET.SubElement(item,'pubDate').text=format_datetime(datetime.datetime.fromisoformat(a['published_at']))
   full='<p>'+escaped(a.get('lead',a['description']))+'</p><p>'+escaped(a['problem']['text'])+'</p>'+''.join('<h2>'+escaped(sec['title'])+'</h2><ul>'+''.join('<li>'+escaped(t)+'</li>' for t in sec['items'])+'</ul>' for sec in a['sections'])+'<p>공식 출처: '+escaped(a['source'])+'</p>'
   ET.SubElement(item,'{http://purl.org/rss/1.0/modules/content/}encoded').text=full
 ET.ElementTree(rss).write(out/'rss.xml',encoding='utf-8',xml_declaration=True)
 adsfile=out/'ads.txt'
 if config['ads']['enabled']:adsfile.write_text('google.com, '+config['ads']['publisher_id']+', DIRECT, f08c47fec0942fa0\n')
 elif adsfile.exists():adsfile.unlink()
