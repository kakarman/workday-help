"""Validate disclosure, opt-in placement, and the rolling seven-day limit."""
import sys,json
from pathlib import Path
from datetime import datetime,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from book_support import note_selections
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'content/articles.json').read_text())
book=json.loads((root/'content/author-book.json').read_text())
selected={a['slug'] for _,a,_ in note_selections(data,book)}
for article in data:
 page=(root/'dist'/article['slug']/'index.html').read_text()
 assert page.count('class="author-book-note"')==(1 if article['slug'] in selected else 0)
 if article['slug'] in selected:
  assert book['yes24_url'] in page
  assert '운영자가 쓴 책을 소개합니다.' in page
  assert page.index('class="author-book-note"')<page.index('<button type="button" data-share-guide>')
  assert page.index('확인한 공식 자료')<page.index('class="author-book-note"')
t=datetime.fromisoformat('2026-11-22T12:00:00+09:00')
def article(i,days):
 return {'slug':'sample-'+str(i),'category':'업무 메일','published_at':'2026-11-01T12:00:00+09:00','author_book_note':{'theme':'collaboration','added_at':(t+timedelta(days=days)).isoformat()}}
try:
 note_selections([article(1,0),article(2,1),article(3,6)],book)
except ValueError as error:
 assert 'At most two' in str(error)
else: raise AssertionError('Seven-day quota did not reject a third note')
assert len(note_selections([article(1,0),article(2,1),article(3,7)],book))==3
bad=article(1,0);bad['category']='브라우저'
try: note_selections([bad],book)
except ValueError: pass
else: raise AssertionError('Unrelated category accepted')
print('PASS: opt-in notes, author disclosure, end placement, seven-day cap, unsupported theme/category rejected')

