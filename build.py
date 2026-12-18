import json,pathlib,html,re
from enhancements import published_at,publication_label
p=pathlib.Path(__file__).resolve().parent
d=p/'dist'; d.mkdir(exist_ok=True)
data=json.loads((p/'content/articles.json').read_text())
css='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f7f8f5;color:#202d29;font-family:system-ui,-apple-system,"Noto Sans KR",sans-serif;line-height:1.75}a{color:inherit}button,input{font:inherit}a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #d77c39;outline-offset:4px}.wrap{max-width:1100px;margin:auto;padding:0 24px}header{border-bottom:1px solid #dce2dc;background:#fff}nav{display:flex;justify-content:space-between;align-items:center;min-height:82px;gap:20px}.brand{text-decoration:none;font-size:22px;font-weight:850;letter-spacing:-1px}.brand span{color:#22705d}nav small{color:#627169}.hero{padding:76px 0 50px;max-width:760px}.eyebrow{color:#22705d;font-weight:750;font-size:13px;letter-spacing:2px}h1{font-size:clamp(32px,5.5vw,58px);line-height:1.25;letter-spacing:-2px;margin:20px 0}p{word-break:keep-all}.hero p{color:#5b6861;font-size:18px}.search{display:flex;background:white;border:1px solid #c5d0c7;border-radius:14px;align-items:center;padding:10px 18px;gap:12px;margin-top:28px}.search input{border:0;background:none;width:100%;padding:9px;min-width:0;outline-offset:0}.chips{display:flex;gap:9px;margin:4px 0 30px;flex-wrap:wrap}.chips button{border:1px solid #d8e0d9;border-radius:30px;background:white;padding:8px 20px;cursor:pointer}.chips button[aria-pressed=true]{background:#245d4e;color:#fff;border-color:#245d4e}.section-head{display:flex;align-items:center;justify-content:space-between;gap:12px}.section-head h2{font-size:23px;letter-spacing:-1px}.section-head span{font-size:13px;color:#647369}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.card{background:white;border:1px solid #e0e5df;border-radius:16px;padding:28px;text-decoration:none;display:flex;flex-direction:column;transition:transform .15s,border-color .15s}.card:hover{transform:translateY(-3px);border-color:#609380}.tag{font-size:12px;font-weight:750;color:#22705d}.card h3{font-size:22px;line-height:1.5;letter-spacing:-.6px;margin:14px 0 8px}.card p{color:#617168;font-size:15px;margin:0 0 24px}.card .bottom{font-size:13px;color:#768278;margin-top:auto;display:flex;justify-content:space-between}.note{margin:38px 0;padding:24px 28px;background:#eaf0e9;border-radius:14px}.note h2{font-size:18px;margin:0 0 8px}.note p{margin:0;color:#53645a;font-size:14px}footer{margin-top:60px;border-top:1px solid #dce2dc;padding:30px 0 45px;color:#66776b;font-size:13px}.footlinks{display:flex;gap:20px;flex-wrap:wrap}.article{max-width:760px;margin:48px auto}.article h1{font-size:clamp(30px,4vw,44px);letter-spacing:-1.5px}.article h2{margin:36px 0 12px;font-size:23px}.article p{font-size:17px}.article .meta{font-size:13px;color:#68776d}.article .lead{padding:24px;border-left:4px solid #2b765e;background:#eaf0e9;border-radius:0 12px 12px 0}.article li{margin:12px 0}.article .source{overflow-wrap:anywhere;font-size:14px}.hidden{display:none!important}.back{color:#22705d;text-decoration:none;font-size:14px}.article button{padding:10px 18px;background:#245d4e;color:white;border:0;border-radius:8px;cursor:pointer}@media(max-width:620px){.wrap{padding:0 20px}nav{min-height:70px}.brand{font-size:20px}nav small{font-size:11px}.hero{padding:44px 0 26px}h1{letter-spacing:-1.3px}.hero p{font-size:16px}.grid{grid-template-columns:1fr}.card{padding:23px}.card h3{font-size:20px}.section-head{align-items:baseline}.section-head span{font-size:11px}.article{margin-top:28px}.article p{font-size:16px}.note{padding:22px}.chips button{padding:7px 17px}}@media print{header,footer,.back,button{display:none}.article{margin:0;max-width:none}body{background:white}}'''
css+='figure{margin:24px 0}figure img{display:block;width:100%;height:auto;border-radius:14px}figcaption{font-size:13px;color:#68776d;margin-top:10px;line-height:1.7}.problem{margin:30px 0 42px}'
css+=' .method{margin:32px 0}.method-list{padding:0 0 0 23px;margin:14px 0}.method-list li{padding:5px 0 5px 6px;line-height:1.85}.method-list li::marker{color:#22705d}.method-list strong{font-weight:750;color:#245d4e}'
css+=' .exercise,.result{padding:24px;background:#eef3ed;border:1px solid #d7e2d5;border-radius:16px;margin:32px 0}.exercise h2,.result h2{margin-top:0}.downloads{display:flex;gap:10px;flex-wrap:wrap}.download{display:inline-flex;align-items:center;min-height:48px;padding:10px 16px;border-radius:9px;background:#245d4e;color:white;text-decoration:none;font-size:15px}.article ol{padding-left:24px}.article li{overflow-wrap:anywhere}.article .source a{display:inline-block;min-height:44px;padding:6px 0}.chips button{min-height:44px}input[type=search]{min-height:44px}@media(max-width:620px){.exercise,.result{padding:18px}.download{width:100%;font-size:14px}.article h2{font-size:21px}.article .meta{font-size:12px}nav small{max-width:125px;text-align:right}.article p{line-height:1.85}}'
css=(p/'design/editorial.css').read_text()
(d/'style.css').write_text(css)
def shell(title,desc,body,prefix=''):
 return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="description" content="{html.escape(desc)}"><title>{html.escape(title)} · 일하다 막힐 때</title><link rel="stylesheet" href="{prefix}style.css?v=policy-a-20261218"></head><body><header><nav class="wrap"><a class="brand" href="{prefix}index.html">일하다 <span>막힐 때.</span></a><small>처음 하는 회사 일, 쉬운 업무 가이드</small></nav></header>{body}<footer><div class="wrap"><div class="footlinks"><a href="{prefix}about.html">사이트 소개</a><a href="{prefix}privacy.html">개인정보 안내</a><a href="{prefix}editorial.html">콘텐츠 원칙</a></div><p>© 2026 일하다 막힐 때 · 신입 직장인을 위한 업무 가이드 · 광고 및 방문 분석 미연결</p></div></footer></body></html>'''
PATH_ICON='<svg class="path-card-icon" viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><rect x="2.5" y="3.5" width="15" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M5.5 8h9M5.5 12h6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
ARROW_ICON='<svg class="path-arrow" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M6 3.5 10.5 8 6 12.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
KEY_ICON='<svg class="path-card-icon" viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><rect x="2" y="4.5" width="16" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M5 8h1.5M8.25 8h1.5M11.5 8h1.5M14.5 8h.5M5 11h1.5M8 11h4M13.5 11H15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
def render_keys(keys):
 parts=[k.strip() for k in keys.split(' + ') if k.strip()] if ' + ' in keys else [k.strip() for k in keys.split('+') if k.strip()]
 if not parts:parts=[keys.strip()]
 return '<span class="kbd-combo">'+'<span class="kbd-plus" aria-hidden="true">+</span>'.join('<kbd>'+html.escape(k)+'</kbd>' for k in parts)+'</span>'
def render_path_card(card,default_source=''):
 raw_steps=card.get('steps') if card.get('steps') is not None else card.get('path')
 if isinstance(raw_steps,str):steps=[x.strip() for x in re.split(r'\s*(?:→|>)\s*',raw_steps) if x.strip()]
 elif isinstance(raw_steps,list):steps=[str(x).strip() for x in raw_steps if str(x).strip()]
 else:steps=[]
 shortcuts=[]
 if card.get('shortcut'):shortcuts.append((str(card.get('shortcut_label','단축키')).strip(),str(card['shortcut']).strip()))
 for item in card.get('shortcuts',[]):
  if isinstance(item,dict):
   k=str(item.get('keys') or item.get('shortcut') or '').strip()
   if k:shortcuts.append((str(item.get('label','')).strip(),k))
  elif isinstance(item,str) and item.strip():shortcuts.append(('',item.strip()))
 if not steps and not shortcuts:return ''
 default_title='공식 메뉴 경로 · 단축키' if steps and shortcuts else ('공식 메뉴 경로' if steps else '공식 단축키')
 title=html.escape(str(card.get('title') or default_title))
 env=str(card.get('environment') or card.get('env') or '').strip()
 env_html='<span class="path-card-env">'+html.escape(env)+'</span>' if env else ''
 steps_html=''
 if steps:
  items=[]
  for idx,step in enumerate(steps):
   sep=ARROW_ICON if idx>0 else ''
   cls='path-step path-step-final' if idx==len(steps)-1 else 'path-step'
   items.append(f'<li class="path-step-item">{sep}<span class="{cls}">{html.escape(step)}</span></li>')
  steps_html='<ol class="path-steps" aria-label="공식 메뉴 경로">'+''.join(items)+'</ol>'
 shortcuts_html=''
 if shortcuts:
  rows=[]
  for label,keys in shortcuts:
   lbl='<span class="shortcut-label">'+html.escape(label)+'</span>' if label else ''
   rows.append(f'<div class="shortcut-row">{KEY_ICON}{lbl}{render_keys(keys)}</div>')
  shortcuts_html='<div class="path-shortcuts" aria-label="공식 단축키">'+''.join(rows)+'</div>'
 note=str(card.get('note') or '').strip()
 note_html='<p class="path-card-note">'+html.escape(note)+'</p>' if note else ''
 src=str(card.get('source') or default_source or '').strip()
 src_label=str(card.get('source_label') or '공식 도움말 기준').strip()
 src_html='<p class="path-card-source"><a href="'+html.escape(src,quote=True)+'" target="_blank" rel="noopener noreferrer">'+html.escape(src_label)+' ↗</a></p>' if src else ''
 return f'<aside class="official-path-card" aria-label="{title}"><div class="path-card-head"><strong class="path-card-title">{PATH_ICON}{title}</strong>{env_html}</div>{steps_html}{shortcuts_html}{note_html}{src_html}</aside>'
def path_cards_block(a):
 cards=a.get('path_cards',[]) or ([a['path_card']] if a.get('path_card') else [])
 return ''.join(render_path_card(card,a.get('source','')) for card in cards)
def render_section(section,i,default_source=''):
 title=html.escape(section['title'])
 items=''.join('<li>'+emphasize(text)+'</li>' for text in section['items'])
 visual=''
 if section.get('key_tip'):visual+='<p class="key-tip">'+html.escape(section['key_tip'])+'</p>'
 sec_cards=section.get('path_cards',[]) or ([section['path_card']] if section.get('path_card') else [])
 for card in sec_cards:visual+=render_path_card(card,default_source)
 shots=section.get('screenshots',[]) or ([section['screenshot']] if section.get('screenshot') else [])
 for shot in shots:
  visual+='<figure class="step-screenshot"><a href="../'+html.escape(shot['image'],quote=True)+'" target="_blank" rel="noopener"><img src="../'+html.escape(shot['image'],quote=True)+'" width="'+str(shot['width'])+'" height="'+str(shot['height'])+'" style="width:'+str(shot['width'])+'px" alt="'+html.escape(shot['alt'],quote=True)+'" loading="lazy"></a><figcaption>'+html.escape(shot['caption'])+'<br><a href="'+html.escape(shot['source'],quote=True)+'" target="_blank" rel="noopener noreferrer">'+html.escape(shot['credit'])+'</a></figcaption></figure>'
 return f'<section class="method"><h2>{i+1}. {title}</h2><ul class="method-list">{items}</ul>{visual}</section>'
def emphasize(text):
 text=html.escape(text)
 # Highlight menu paths as a unit without interpreting content as HTML.
 if ' → ' in text:
  text='<strong>'+text+'</strong>'
 return text

def exercise_block(a):
 if not a.get('downloads'):return ''
 links=''.join('<a class="download" download href="../examples/'+html.escape(x['file'],quote=True)+'">↓ '+html.escape(x['label'])+'</a>' for x in a['downloads'])
 items=''.join('<li>'+emphasize(x)+'</li>' for x in a['exercise'])
 return '<section class="exercise"><h2>예제로 함께 따라 해보세요</h2><p>실제 고객 정보가 없는 가상 데이터입니다. 파일은 기기에 내려받으며 서버에 업로드하지 않아요.</p><div class="downloads">'+links+'</div><ol>'+items+'</ol></section>'
def checks_block(a):
 return '<section class="result"><h2>이렇게 보이면 해결됐어요</h2><ul>'+''.join('<li>'+html.escape(x)+'</li>' for x in a['checks'])+'</ul></section>'

def problem_block(a,prefix='../'):
 problem=a.get('problem')
 if not problem:return ''
 comic=problem.get('comic')
 if comic:
  panels=''
  for i,line in enumerate(comic['lines']):
   panels+=f'<div class="comic-panel"><svg xmlns="http://www.w3.org/2000/svg" viewBox="{i*768} {comic["y"]} 768 {comic["height"]}" role="img" aria-label="{html.escape(line,quote=True)}"><image href="{prefix}assets/office-comics.png" width="1536" height="1024"/></svg><p class="comic-dialogue">{html.escape(line)}</p></div>'
  picture='<div class="comic-panels">'+panels+'</div>'
 else:
  picture='<img src="'+prefix+html.escape(problem['image'],quote=True)+'" width="640" height="440" alt="'+html.escape(problem['alt'],quote=True)+'">'
 return '<section class="problem"><h2>'+html.escape(problem['title'])+'</h2><p>'+html.escape(problem['text'])+'</p><figure>'+picture+'<figcaption>'+html.escape(problem['caption'])+'</figcaption></figure></section>'

cards=''
for a in sorted(data,key=published_at,reverse=True):
 slug=a['slug']; (d/slug).mkdir(exist_ok=True)
 sections=''.join(render_section(section,i,a['source']) for i,section in enumerate(a['sections']))
 additional_sources=''.join('<p class="source"><a href="'+html.escape(x['url'],quote=True)+'" rel="noopener noreferrer" target="_blank">'+html.escape(x['label'])+'</a></p>' for x in a.get('additional_sources',[]))
 related=''.join(f'<li><a href="../{b["slug"]}/index.html">{b["title"]}</a></li>' for b in data if b['slug']!=slug and b['category']==a['category'])
 body=f'''<main class="wrap"><article class="article"><a class="back" href="../index.html">← 모든 가이드</a><p class="eyebrow">{a['category']} / 실전 가이드</p><h1>{a['title']}</h1>{publication_label(a,'p')}<aside class="version-note"><strong>사용 환경에 따라 화면이 다를 수 있어요</strong><p>프로그램 버전, Windows·Mac·웹·모바일, 표시 언어에 따라 메뉴 이름과 위치, 단축키가 달라질 수 있어요. 각 이미지 설명에서 해당 환경과 언어를 먼저 확인해 주세요.</p></aside><p class="lead">{html.escape(a.get('lead',a['description']))}</p>{problem_block(a)}{path_cards_block(a)}{exercise_block(a)}{sections}{checks_block(a)}<aside class="note"><h2>화면 이름이 조금 다를 수 있어요</h2><p>앱 버전과 회사 관리 정책에 따라 메뉴가 다를 수 있습니다. 원본 파일을 보관하고 복사본에서 먼저 확인하세요.</p></aside><h2>확인한 공식 자료</h2><p class="source"><a href="{a['source']}" target="_blank" rel="noopener noreferrer">공식 도움말에서 최신 안내 확인 ↗</a></p>{additional_sources}<h2>함께 보면 좋은 가이드</h2><ul>{related}</ul><button type="button" data-share-guide>공유하기</button><p class="share-status" data-share-status role="status" aria-live="polite"></p><script src="../share.js"></script></article></main>'''
 (d/slug/'index.html').write_text(shell(a['title'],a['description'],body,'../'))
 cards+=f'''<a class="card" href="{slug}/index.html" data-category="{a['category']}" data-search="{a['title']} {a['description']}"><span class="tag">{a['category']} · PC 가이드</span><h3>{a['title']}</h3><p>{a['description']}</p><span class="bottom">{publication_label(a)}<span aria-hidden="true">읽어보기 ↗</span></span></a>'''
body='''<main class="wrap home-layout"><section class="hero"><div><span class="eyebrow">직장인 생활 기술 · 디지털 편</span><h1>처음 하는 회사 일,<br>막히는 순간마다 펼쳐보세요.</h1><p>물어보기엔 사소하고, 혼자 하기엔 막막한 순간.<br>엑셀·파일·문서·메일·브라우저 사용법을 실제 화면과 함께 안내해요.</p><img class="header-illustration" src="assets/header-guide.png" alt="PC 문제로 막힌 직장인이 그림과 체크리스트 안내를 따라 문제를 해결하는 모습을 담은 설명용 만화" width="2172" height="724" fetchpriority="high" decoding="async"></div><label class="search"><span aria-hidden="true">⌕</span><input type="search" id="search" aria-label="문제나 프로그램 이름으로 가이드 검색" placeholder="어디서 막혔나요? 예: 엑셀, 다운로드"></label></section><nav class="chips" aria-label="가이드 분류"><strong class="lnb-title">카테고리</strong><a class="start-guide-link" id="start-here" href="/start-here/">처음이라면 여기부터</a><button aria-pressed="true" data-filter="전체">전체</button><button aria-pressed="false" data-filter="엑셀">엑셀</button><button aria-pressed="false" data-filter="브라우저">브라우저</button><button aria-pressed="false" data-filter="파일·폴더">파일·폴더</button><button aria-pressed="false" data-filter="문서·PDF">문서·PDF</button><button aria-pressed="false" data-filter="업무 메일">업무 메일</button></nav><section><div class="section-head"><h2>최근 올라온 해결 노트</h2><span id="count" aria-live="polite">가이드 0개</span></div><div class="grid">'''+cards+'''</div><p id="empty" class="hidden" role="status">일치하는 가이드가 없어요. 다른 단어로 검색해 보세요.</p></section><aside class="note"><h2>복잡한 설명 대신, 필요한 순서만.</h2><p>공식 도움말을 바탕으로 해결 순서를 정리합니다. 각 글에서 적용 환경과 자료 확인 날짜를 확인할 수 있어요. 설명용 만화와 실제 화면을 구분해 표시하며, 메뉴 위치는 버전에 따라 달라질 수 있어요.</p></aside></main><script src="app.js"></script>'''
body=body.replace('가이드 0개',f'가이드 {len(data)}개')
body=body.replace('엑셀·파일·문서·메일·브라우저 사용법','엑셀·파일·문서·메일·브라우저·기본 PC 사용법').replace('<button aria-pressed="false" data-filter="업무 메일">업무 메일</button></nav>','<button aria-pressed="false" data-filter="업무 메일">업무 메일</button><button aria-pressed="false" data-filter="기본 PC">기본 PC</button></nav>')

start_body='<main class="wrap"><article class="article start-page"><nav class="breadcrumbs" aria-label="현재 위치"><a href="/">홈</a><span aria-hidden="true">›</span><span>처음이라면 여기부터</span></nav>'+(p/'content/start-here.html').read_text()+'</article></main>'
(d/'start-here').mkdir(exist_ok=True)
(d/'start-here/index.html').write_text(shell('처음이라면 여기부터','처음 맡은 회사 업무를 파일·엑셀·문서·브라우저 순서로 따라가며 관련 가이드를 찾아보세요.',start_body,'../'))

(d/'index.html').write_text(shell('홈','신입 직장인을 위한 엑셀·파일·문서·메일·브라우저·기본 PC 업무 가이드. 실제 화면과 짧은 단계로 처음 하는 회사 일을 도와드립니다.',body))
(d/'app.js').write_text('''let category='전체';const search=document.querySelector('#search');function filter(){let n=0;const q=search.value.trim().toLowerCase();document.querySelectorAll('.card').forEach(c=>{const show=(category==='전체'||c.dataset.category===category)&&c.dataset.search.toLowerCase().includes(q);c.hidden=!show;c.classList.toggle('hidden',!show);if(show)n++});document.querySelector('#count').textContent=`가이드 ${n}개`;document.querySelector('#empty').classList.toggle('hidden',n!==0)}search.addEventListener('input',filter);document.querySelectorAll('[data-filter]').forEach(b=>b.addEventListener('click',()=>{category=b.dataset.filter;document.querySelectorAll('[data-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));filter()}));''')
(d/'share.js').write_text('''const shareButton=document.querySelector('[data-share-guide]');
const shareStatus=document.querySelector('[data-share-status]');
async function copyGuideUrl(){
 if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(window.location.href);return}
 const field=document.createElement('textarea');field.value=window.location.href;field.setAttribute('readonly','');field.style.position='fixed';field.style.opacity='0';document.body.appendChild(field);field.select();const copied=document.execCommand('copy');field.remove();if(!copied)throw new Error('copy failed')
}
if(shareButton)shareButton.addEventListener('click',async()=>{
 const description=document.querySelector('meta[name="description"]')?.content||'';
 try{
  if(navigator.share){await navigator.share({title:document.title,text:description,url:window.location.href});shareStatus.textContent='공유가 완료됐어요.'}
  else{await copyGuideUrl();shareStatus.textContent='글 주소를 복사했어요.'}
 }catch(error){
  if(error&&error.name==='AbortError'){shareStatus.textContent='공유를 취소했어요.';return}
  try{await copyGuideUrl();shareStatus.textContent='글 주소를 복사했어요.'}catch{shareStatus.textContent='주소를 복사하지 못했어요. 브라우저 주소를 직접 복사해 주세요.'}
 }
});''')
for slug,title,text in [('about','사이트 소개','일하다 막힐 때는 처음 사무 업무를 맡은 직장인이 파일·문서·PC·브라우저를 사용하며 겪는 불편을 해결하는 개인 운영 안내 사이트입니다. 특정 회사의 공식 서비스가 아닙니다.'),('privacy','개인정보 안내','현재 시제품에는 회원가입, 문의 폼, 광고 코드, 방문 분석 코드와 외부 폰트가 없습니다. 이 페이지는 파일 업로드를 받지 않습니다. 공개 호스팅 제공자의 접속 로그와 개인정보 처리 조건은 서비스를 선정한 뒤 안내합니다. 향후 광고나 분석 서비스를 연결하기 전 실제 수집 항목, 목적, 보관 및 관련 설정을 반영해 안내를 갱신합니다.'),('editorial','콘텐츠 원칙','공식 문서를 우선 확인하고 적용 환경과 확인 날짜를 표시합니다. AI를 초안 작성에 활용하며 실제로 하지 않은 사용 경험을 꾸미지 않습니다. 직접 재현 여부를 구분하고, 불확실한 해결법은 게시를 보류합니다. 기존 글과 겹치는 주제를 반복 발행하지 않습니다. 보안 기능을 무조건 해제하도록 권하지 않습니다. 오류가 확인되면 수정 이력을 남깁니다.')]:
 (d/(slug+'.html')).write_text(shell(title,title,f'<main class="wrap"><article class="article"><a class="back" href="index.html">← 홈으로</a><h1>{title}</h1><p>{text}</p></article></main>'))
# A portable one-file review copy: same search, category filters and full articles, no fetch required.
home=(d/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>').replace('<script src="app.js"></script>','<script>'+(d/'app.js').read_text()+'</script>')
for a in data:
 home=home.replace(f'href="{a["slug"]}/index.html"',f'href="#{a["slug"]}"')
 full=''.join(f'<article class="article" id="{a["slug"]}"><a class="back" href="#">↑ 가이드 목록</a><p class="eyebrow">{a["category"]}</p><h1>{a["title"]}</h1>'+path_cards_block(a)+''.join(render_section(section,i,a["source"]) for i,section in enumerate(a['sections']))+f'<p><a href="{a["source"]}">공식 자료 확인 ↗</a></p></article>' for a in data)
home=home.replace('</main>','<div class="wrap">'+full+'</div></main>')
for slug in ['about','privacy','editorial']:home=home.replace(f'href="{slug}.html"',f'href="#{slug}"')
info=''.join(f'<section class="article" id="{slug}"><h2>{title}</h2><p>{text}</p></section>' for slug,title,text in [('about','사이트 소개','비개발자 직장인을 위한 디지털 사용 설명서. 공개 전 시제품입니다.'),('privacy','개인정보 안내','광고·분석·회원가입·파일 업로드 기능이 없습니다. 호스팅 확정 후 개인정보 안내를 갱신합니다.'),('editorial','콘텐츠 원칙','공식 자료 확인, 환경과 날짜 표시, AI 활용 공개, 미확인 내용 보류를 원칙으로 합니다.')])
home=home.replace('</main>',info+'</main>'); (p/'미리보기.html').write_text(home)
print('Built',len(data),'guides:',d)

from enhancements import apply_enhancements
apply_enhancements(p,data)
from seo import apply
apply(p,data)

from analytics_support import apply_analytics
apply_analytics(p,data)

from view_support import apply_views
apply_views(p,data)

from book_support import apply_author_book
apply_author_book(p,data)
