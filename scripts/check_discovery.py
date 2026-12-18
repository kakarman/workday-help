"""Check page types, factual provenance, identity links, and discovery resources."""
import json,re,struct,xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit,unquote
root=Path(__file__).resolve().parents[1];out=root/'dist'
data=json.loads((root/'content/articles.json').read_text());identity=json.loads((root/'content/site-identity.json').read_text())
origin=json.loads((root/'site-config.json').read_text())['origin']
def nodes(path):
 s=(out/path).read_text()
 blocks=re.findall(r'<script type="application/ld\+json">(.*?)</script>',s)
 assert len(blocks)==1,path
 graph=json.loads(blocks[0])['@graph']
 assert len({n['@id'] for n in graph})==len(graph),path
 assert not any(n['@type'] in ['FAQPage','Product','Organization'] for n in graph),path
 assert not any(x in blocks[0] for x in ['[작성자','[로고','조회수 확인 중','읽어보기'])
 for kind in ['WebSite','Brand','Person']:assert any(n['@type']==kind for n in graph),(path,kind)
 assert 'href="/favicon.ico"' in s and 'href="/llms.txt"' in s
 return s,graph
home,g=nodes('index.html')
assert any(n['@type']=='CollectionPage' for n in g)
assert not any(n['@type']=='Article' for n in g)
items=next(n for n in g if n['@type']=='ItemList')
cards=re.findall(r'<a class="card" href="([^"]+)"',home)
assert [urlsplit(n['url']).path for n in items['itemListElement']]==cards
assert items['numberOfItems']==len(data)
about,_=nodes('about.html')
assert 'id="operator"' in about and identity['operator']['description'] in about
for a in data:
 s,g=nodes(a['slug']+'/index.html');article=next(n for n in g if n['@type']=='Article')
 assert article['headline']==a['title']
 assert article['datePublished']==a['published_at'] and article['dateModified']==a['modified_at']
 assert article['author']==article['publisher']=={'@id':origin+'/#operator'}
 assert a['source'] in article['citation']
 assert 'class="editor-note"' in s and 'rel="author">'+identity['operator']['name'] in s
 assert '공식 자료' in s and 'AI를 활용해' in s
 assert len(re.findall(r'<ul class="method-list">',s))>=3
 assert 'data-nosnippet' in s
llms=(out/'llms.txt').read_text()
assert llms.startswith('# '+identity['site_name']+'\n')
for url in re.findall(r'\[[^\]]+\]\((https://[^)]+)\)',llms):
 u=urlsplit(url);assert u.netloc==urlsplit(origin).netloc
 path=unquote(u.path).lstrip('/');file=out/path
 if u.path.endswith('/'):file=file/'index.html'
 if not file.exists() and not file.suffix:file=file.with_suffix('.html')
 assert file.is_file(),url
for a in data:assert origin+'/'+a['slug']+'/' in llms
assert '/faq)' not in llms
assert origin+'/about#operator' in llms
# Regression: only direct, preferred information-page URLs belong in discovery metadata.
site_urls=[n.text for n in ET.parse(out/'sitemap.xml').getroot().findall('{*}url/{*}loc')]
assert len(site_urls)==len(set(site_urls)) and site_urls==sorted(site_urls)
for slug,kind in [('about','AboutPage'),('feedback','ContactPage'),('privacy','WebPage'),('editorial','WebPage')]:
 s,g=nodes(slug+'.html');url=origin+'/'+slug
 assert re.findall(r'<link rel="canonical" href="([^"]+)"',s)==[url]
 assert 'property="og:url" content="'+url+'"' in s
 assert any(n['@type']==kind and n.get('url')==url for n in g)
 assert url in site_urls and url+'.html' not in site_urls
for file in out.rglob('*.html'):
 for href in re.findall(r'href="([^"]+)"',file.read_text()):
  u=urlsplit(href)
  if not u.netloc and not u.scheme:assert not u.path.endswith('.html'),(file,href)
# Feeds must expose the newest articles first without changing publication dates.
items=ET.parse(out/'rss.xml').findall('./channel/item')
feed_dates=[parsedate_to_datetime(item.findtext('pubDate')) for item in items]
assert feed_dates==sorted(feed_dates,reverse=True)
assert [item.findtext('link') for item in items]==[origin+'/'+a['slug']+'/' for a in sorted(data,key=lambda a:datetime.fromisoformat(a['published_at']),reverse=True)]
for name,size in [('favicon.png',96),('apple-touch-icon.png',180),('brand-mark.png',512)]:
 blob=(out/name).read_bytes();assert blob[:8]==b'\x89PNG\r\n\x1a\n'
 assert struct.unpack('>II',blob[16:24])==(size,size)
assert (out/'favicon.ico').read_bytes()[:4]==b'\0\0\1\0'
print('PASS: page types, identity, citations, preferred URLs, deterministic sitemap, newest-first RSS, favicons and llms links')

