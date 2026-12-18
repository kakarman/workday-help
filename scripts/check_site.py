from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1];dist=root/'dist';data=json.loads((root/'content/articles.json').read_text());ledger=json.loads((root/'content/publishing-ledger.json').read_text())
slugs=set();cycles=set()
for a in data:
 assert re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',a['slug']),a['slug']
 assert a['slug'] not in slugs,'Duplicate slug';slugs.add(a['slug'])
 assert a['category'] in ('엑셀','브라우저','파일·폴더','문서·PDF','업무 메일','기본 PC'),'Add categories to navigation before publishing new topics'
 assert all(a.get(k) for k in ['title','description','environment','source','checked','verification','problem','checks','published_at','modified_at','lead','summary'])
 source=urlsplit(a['source']);assert source.scheme=='https' and source.hostname in ('support.microsoft.com','support.google.com','learn.microsoft.com'),a['source']
 assert len(a['sections'])>=3 and all(x.get('title') and len(x.get('items',[]))>=2 for x in a['sections'])
 assert (dist/a['slug']/'index.html').exists()
 path_cards=(a.get('path_cards',[]) or ([a['path_card']] if a.get('path_card') else []))+[card for sec in a['sections'] for card in (sec.get('path_cards',[]) or ([sec['path_card']] if sec.get('path_card') else []))]
 shots=[shot for sec in a['sections'] for shot in (sec.get('screenshots',[]) or ([sec['screenshot']] if sec.get('screenshot') else []))]
 assert len(path_cards)>=1 or len(shots)>=2,'Policy A: official menu path/shortcut card (required for new posts) or at least two real screenshots required'
 for card in path_cards:
  raw_steps=card.get('steps') if card.get('steps') is not None else card.get('path')
  if isinstance(raw_steps,str):steps=[x.strip() for x in re.split(r'\s*(?:→|>)\s*',raw_steps) if x.strip()]
  elif isinstance(raw_steps,list):steps=[str(x).strip() for x in raw_steps if str(x).strip()]
  else:steps=[]
  raw_shortcuts=card.get('shortcuts') or ([] if not card.get('shortcut') else [card['shortcut']])
  shortcuts=[x for x in raw_shortcuts if (isinstance(x,dict) and (x.get('keys') or x.get('shortcut'))) or (isinstance(x,str) and x.strip())]
  assert len(steps)>=2 or len(shortcuts)>=1,'Official path card must include menu steps (2+) or a shortcut'
  if card.get('source'):
   cs=urlsplit(card['source']);assert cs.scheme=='https' and cs.hostname in ('support.microsoft.com','support.google.com','learn.microsoft.com'),card['source']
 if path_cards:
  assert 'class="official-path-card"' in (dist/a['slug']/'index.html').read_text(),'Rendered official path card missing'
 if shots:
  assert len({(dist/shot['image']).read_bytes() for shot in shots})==len(shots),'Attached screenshots must be distinct'
  assert all(shot.get('source') and shot.get('credit') and shot.get('alt') for shot in shots),'Screenshot attribution required'
 assert a['problem'].get('alt') and a['problem'].get('caption'),'Problem comic alt and caption required'
 if a['problem'].get('comic'):assert (dist/'assets/office-comics.png').exists()
 else:assert a['problem'].get('image') and (dist/a['problem']['image']).exists()
for row in ledger:
 assert row['cycle'] not in cycles,'Duplicate publication cycle';cycles.add(row['cycle']);assert row['slug'] in slugs
class Check(HTMLParser):
 def handle_starttag(self,t,attrs):
  for k,v in attrs:
   if k not in ('href','src') or not v:continue
   u=urlsplit(v)
   if not u.scheme and not u.netloc and u.path:
    target=(dist/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (self.file.parent/unquote(u.path))
    if not target.exists() and not target.suffix:target=target.with_suffix('.html')
    assert target.exists(),(self.file,v)
for file in dist.rglob('*.html'):
 parser=Check();parser.file=file;parser.feed(file.read_text());s=file.read_text()
 assert s.count('rel="canonical"')==1,file
 assert 'property="og:image"' in s and 'application/rss+xml' in s,file
 for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s):json.loads(raw)
for name in ['sitemap.xml','rss.xml']:ET.parse(dist/name)
# Read the rendered list independently of the generator: newest publication first.
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo,ZoneInfoNotFoundError
try:KST=ZoneInfo('Asia/Seoul')
except ZoneInfoNotFoundError:KST=timezone(timedelta(hours=9))
home=(dist/'index.html').read_text()
cards=re.findall(r'<a class="card" href="/([^/]+)/"[^>]*>(.*?)</a>',home,re.S)
by_slug={a['slug']:a for a in data}
assert len(cards)==len(data),'Every guide must appear in the home list'
actual_times=[datetime.fromisoformat(by_slug[slug]['published_at']) for slug,_ in cards]
assert actual_times==sorted(actual_times,reverse=True),'Home guides must be newest first'
for slug,card in cards:
 day=datetime.fromisoformat(by_slug[slug]['published_at']).astimezone(KST).date()
 time_tag=f'<time datetime="{day.isoformat()}">{day.strftime("%Y.%m.%d")}</time>'
 assert time_tag in card,('Missing home publication date',slug)
 assert time_tag in (dist/slug/'index.html').read_text(),('Missing article publication date',slug)
print(f'PASS: {len(data)} articles; unique slugs/cycles, content fields, sources, assets, links and metadata')
