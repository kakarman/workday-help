"""Small, opt-in author-book notes; unrelated guides remain unchanged."""
from datetime import datetime,timedelta
from html import escape
import json

def note_selections(data,book):
 selected=[]
 for article in data:
  note=article.get('author_book_note')
  if not note:continue
  theme=book['themes'].get(note.get('theme'))
  if not theme or article['category'] not in theme['categories']:
   raise ValueError('Book note must match a supported editorial theme: '+article['slug'])
  at=datetime.fromisoformat(note['added_at'])
  if at.tzinfo is None:raise ValueError('Timezone required for book note')
  if at<datetime.fromisoformat(article['published_at']):raise ValueError('Book note cannot predate article')
  selected.append((at,article,theme))
 selected.sort(key=lambda row:(row[0],row[1]['slug']))
 for index,(at,article,theme) in enumerate(selected):
  recent=[x for x in selected[:index] if at-timedelta(days=7)<x[0]<=at]
  if len(recent)>=book['max_per_7_days']:
   raise ValueError('At most two new book notes in any seven days; skip note: '+article['slug'])
 return selected

def apply_author_book(root,data):
 book=json.loads((root/'content/author-book.json').read_text())
 if book['yes24_url']!='https://www.yes24.com/product/goods/167475968':
  raise ValueError('Only the owner-approved book link may be used')
 for at,article,theme in note_selections(data,book):
  file=root/'dist'/article['slug']/'index.html';s=file.read_text()
  note=('<aside class="author-book-note" aria-labelledby="author-book-heading">'
        '<h2 id="author-book-heading">함께 읽는 이야기</h2><p>'+escape(theme['text'])+'</p>'
        '<p><a href="'+escape(book['yes24_url'],quote=True)+'" target="_blank" rel="noopener noreferrer nofollow">책 소개 보기 — YES24</a></p>'
        '<p class="book-availability">'+escape(book['milli_note'])+'</p>'
        '<p class="book-disclosure">운영자가 쓴 책을 소개합니다.</p></aside>')
  marker='<button type="button" data-share-guide>'
  if marker not in s:raise ValueError('Missing article-end placement: '+article['slug'])
  s=s.replace(marker,note+marker,1)
  style=('<style>.author-book-note{margin:2rem 0;padding:1.25rem 0;border-top:1px solid #ddd;background:#FFFFFF;color:#333}'
         '.author-book-note h2{font-size:1.125rem;margin:0 0 .75rem}.author-book-note p{font-size:1rem;line-height:1.8;margin:.5rem 0}'
         '.author-book-note .book-availability,.author-book-note .book-disclosure{font-size:.875rem;color:#666}'
         '.author-book-note a{text-decoration:underline;text-underline-offset:.2em}</style>')
  file.write_text(s.replace('</head>',style+'</head>',1))

