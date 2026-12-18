"""Presentation and navigation improvements applied before search metadata."""
import html,json,re,posixpath,datetime
from urllib.parse import urlsplit,quote
from zoneinfo import ZoneInfo,ZoneInfoNotFoundError
try:KST=ZoneInfo('Asia/Seoul')
except ZoneInfoNotFoundError:KST=datetime.timezone(datetime.timedelta(hours=9))
CATEGORIES={'엑셀':('excel','엑셀 기초와 데이터 정리'),'브라우저':('browser','브라우저와 웹 업무'),'파일·폴더':('files','파일과 폴더 기본 사용법'),'문서·PDF':('documents','문서와 PDF 기본 사용법'),'업무 메일':('email','업무 메일과 파일 공유'),'기본 PC':('pc-basics','기본 PC 사용법')}
def e(s):return html.escape(str(s),quote=True)
def published_at(article):
 value=datetime.datetime.fromisoformat(article['published_at'])
 if value.tzinfo is None:raise ValueError('Publication timestamp must include a timezone')
 return value.astimezone(KST)
def publication_label(article,tag='span'):
 value=published_at(article)
 return f'<{tag} class="published-date">게시일 <time datetime="{value.date().isoformat()}">{value.strftime("%Y.%m.%d")}</time></{tag}>'
def public_path(relative_file):
 # Sites serves flat HTML files at extensionless URLs and index files at directory URLs.
 rel=str(relative_file).lstrip('/')
 if rel=='index.html':return '/'
 if rel.endswith('/index.html'):return '/'+rel[:-len('index.html')]
 return '/'+rel.removesuffix('.html')
def apply_enhancements(root,data):
 out=root/'dist';config=json.loads((root/'site-config.json').read_text());email=config.get('contact_email','');origin=config['origin'].rstrip('/')
 # Real, crawlable category pages, kept in the same familiar blog shell.
 base=(out/'about.html').read_text()
 for category,(slug,desc) in CATEGORIES.items():
  listing=''.join('<li><a href="/'+a['slug']+'/">'+e(a['title'])+'</a>'+publication_label(a)+'<p>'+e(a.get('lead',a['description']))+'</p></li>' for a in sorted(data,key=published_at,reverse=True) if a['category']==category)
  body='<main class="wrap"><article class="article"><nav class="breadcrumbs" aria-label="현재 위치"><a href="/">홈</a><span aria-hidden="true">›</span><span>'+e(category)+'</span></nav><h1>'+e(desc)+'</h1><p>처음 맡은 업무에서 막힌 부분부터 찾아보세요.</p><ul class="category-list">'+listing+'</ul></article></main>'
  s=re.sub(r'<main\b.*?</main>',lambda m:body,base,flags=re.S);s=re.sub(r'<title>.*?</title>','<title>'+e(desc)+' · 일하다 막힐 때</title>',s);s=re.sub(r'<meta name="description"[^>]*>','<meta name="description" content="'+e(category+' 분야를 실제 화면과 단계별 설명으로 안내합니다. 신입 직장인을 위한 적용 환경, 연습 파일, 공식 출처를 함께 확인하세요.')+'">',s)
  # Template is from root, so use root-relative stylesheet/footer links.
  s=s.replace('href="style.css','href="/style.css').replace('href="index.html"','href="/"').replace('href="about.html"','href="/about.html"').replace('href="privacy.html"','href="/privacy.html"').replace('href="editorial.html"','href="/editorial.html"')
  (out/slug).mkdir(exist_ok=True);(out/slug/'index.html').write_text(s)
 contact='<p>문의·오류 제보: <a href="mailto:'+e(email)+'">'+e(email)+'</a></p>' if email else ''
 about='<main class="wrap"><article class="article"><h1>처음 하는 회사 일을 함께 풀어요</h1><p>일하다 막힐 때는 신입 직장인이 파일·엑셀·문서·PDF·업무 메일·브라우저를 사용하며 겪는 작은 문제를 해결하는 개인 운영 사이트입니다. 특정 회사의 공식 서비스가 아닙니다.</p><h2>어떻게 만드나요?</h2><ul><li>AI를 조사·초안·설명용 만화 제작에 활용합니다.</li><li>공식 문서와 실제 화면을 대조하고, 직접 실행한 범위와 공식 자료만 확인한 범위를 구분합니다.</li><li>운영체제·버전·표시 언어가 다르면 화면과 메뉴가 달라질 수 있습니다.</li><li>새 글은 검사와 공개 페이지 확인을 거쳐 게시하며, 근거가 부족하면 발행을 보류합니다.</li></ul><h2>화면이 다르거나 오류를 발견했다면</h2>'+contact+'<p><a href="/feedback.html">오류 제보 방법 보기</a></p><h2>광고와 제휴</h2><p>현재 광고·제휴 링크·방문 분석 코드는 연결하지 않았습니다. 도입 시 해당 내용과 개인정보 안내를 함께 갱신합니다.</p></article></main>'
 about=about.replace('업무 메일·브라우저를 사용하며','업무 메일·브라우저·기본 PC 기능을 사용하며')
 def info_page(name,title,description,body):
  s=re.sub(r'<main\b.*?</main>',lambda m:body,base,flags=re.S);s=re.sub(r'<title>.*?</title>','<title>'+e(title)+' · 일하다 막힐 때</title>',s);s=re.sub(r'<meta name="description"[^>]*>','<meta name="description" content="'+e(description)+'">',s);(out/name).write_text(s)
 info_page('about.html','사이트 소개','신입 직장인을 위한 사이트의 목적, AI 활용·검증 범위와 오류 제보 방법을 안내합니다.',about)
 feedback='<main class="wrap"><article class="article"><h1>화면이 다르거나 내용이 잘못됐나요?</h1><p>어느 단계에서 막혔는지 알려주시면 내용을 확인하고 보완하는 데 도움이 됩니다.</p><ol><li>문제가 있는 글의 주소를 복사해 주세요.</li><li>Windows·Mac·웹·모바일과 프로그램 버전, 표시 언어를 적어 주세요.</li><li>문제가 생긴 단계와 실제로 보이는 내용을 설명해 주세요.</li></ol><p>화면을 보내실 경우 고객명·연락처·회사 내부 자료는 먼저 가려 주세요. 사이트에서 파일을 업로드받지는 않습니다.</p>'+contact+'<p><a class="download" href="mailto:'+e(email)+'?subject='+quote('[일하다 막힐 때] 오류 제보')+'">메일로 오류 제보하기</a></p><p>버튼을 누르면 기기의 메일 작성창이 열립니다. 메일 앱이 연결돼 있지 않으면 위 주소를 복사해 직접 보내 주세요. 버튼을 누르는 것만으로 전송되지는 않습니다.</p></article></main>'
 info_page('feedback.html','오류 제보','글 주소와 사용 환경, 막힌 단계를 운영자에게 이메일로 제보하는 방법을 안내합니다.',feedback)
 side='<aside class="article-sidebar"><strong>업무 가이드</strong><nav aria-label="글 카테고리"><a href="/">전체 글</a>'+''.join('<a href="/'+slug+'/">'+e(cat)+'</a>' for cat,(slug,_) in CATEGORIES.items())+'<a href="/start-here/">처음이라면 여기부터</a></nav></aside>'
 for a in data:
  f=out/a['slug']/'index.html';s=f.read_text();cat_slug=CATEGORIES[a['category']][0]
  s=s.replace('<main class="wrap"><article class="article">','<main class="wrap reading-layout">'+side+'<article class="article">',1)
  s=s.replace('<a class="back" href="../index.html">← 모든 가이드</a>','<nav class="breadcrumbs" aria-label="현재 위치"><a href="/">홈</a><span aria-hidden="true">›</span><a href="/'+cat_slug+'/">'+e(a['category'])+'</a><span aria-hidden="true">›</span><span>해결 가이드</span></nav>',1)
  s=s.replace('</figcaption></figure>','</figcaption></figure>')
  # Enlargement already links to the original, now explain this visible interaction.
  s=s.replace('<figure class="step-screenshot">','<figure class="step-screenshot"><p class="enlarge-note">화면을 누르면 원본 크기로 볼 수 있어요.</p>')
  subject=quote('[일하다 막힐 때] 오류 제보: '+a['title']);body=quote('글 주소: '+origin+'/'+a['slug']+'/\n사용 환경(버전/OS/언어): \n막힌 단계: \n실제로 보이는 내용: ')
  report='<aside class="report-issue"><strong>설명과 내 화면이 다른가요?</strong><p><a href="mailto:'+e(email)+'?subject='+subject+'&amp;body='+body+'">이 글의 오류를 메일로 알려주세요</a> · <a href="/feedback.html">제보 방법</a></p></aside>'
  s=s.replace('<button type="button" data-share-guide>',report+'<button type="button" data-share-guide>',1)
  f.write_text(s)
 # Add a concrete next step without implying popularity or measured behavior.
 next_steps={'chrome-download-folder':('windows-show-file-extensions','파일을 찾았지만 종류를 모르겠다면'),'windows-show-file-extensions':('windows-hide-recent-files','최근 파일 이름이 홈에 남지 않게 하려면'),'windows-screenshot-save-location':('windows-show-file-extensions','찾은 이미지의 파일 형식도 확인하려면'),'windows-hide-recent-files':('onedrive-restore-file-version','최근 파일 표시가 아니라 내용을 되돌려야 한다면'),'onedrive-restore-file-version':('outlook-attachment-or-link','복원한 파일을 동료에게 다시 전달하려면'),'word-remove-blank-page':('word-save-as-pdf','빈 페이지를 정리한 다음 전달용 PDF를 만들려면'),'word-save-as-pdf':('word-accept-tracked-changes','PDF로 저장하기 전에 수정 표시가 남았는지 확인하려면'),'word-accept-tracked-changes':('word-save-as-pdf','수정 표시를 정리한 최종본을 PDF로 보내려면'),'word-remove-first-page-header':('word-save-as-pdf','표지를 정리한 최종본을 PDF로 전달하려면'),'powerpoint-print-speaker-notes':('powerpoint-compress-pictures','노트가 포함된 발표 파일을 메일로 보낼 때 용량이 크다면'),'powerpoint-compress-pictures':('outlook-attachment-or-link','용량을 줄인 파일을 복사본이나 공유 링크로 전달하려면'),'outlook-attachment-or-link':('outlook-recall-sent-email','메일을 잘못 보냈다면 회수 조건부터 확인해요'),'outlook-recall-sent-email':('outlook-schedule-send','다음 메일부터는 보낼 시간을 미리 정하고 싶다면'),'outlook-schedule-send':('outlook-attachment-or-link','예약 메일에 파일을 넣을 때 복사본과 공유 링크를 구분하려면'),'outlook-automatic-replies':('outlook-schedule-send','복귀 뒤 보낼 메일 시간을 미리 정하고 싶다면'),'excel-csv-encoding':('excel-leading-zero','한글이 보이면 고객코드도 확인해요'),'excel-leading-zero':('excel-cell-line-break','코드를 지킨 다음에는 메모를 정리해요'),'excel-cell-line-break':('excel-print-without-cutoff','정리한 표를 인쇄해야 한다면'),'excel-print-without-cutoff':('excel-highlight-duplicate-values','인쇄 전 명단의 중복 항목도 확인하려면'),'excel-highlight-duplicate-values':('excel-print-without-cutoff','중복 항목을 확인한 표를 인쇄해야 한다면'),'chrome-popup':('chrome-notifications','팝업 대신 화면 구석 알림이 반복된다면'),'chrome-notifications':('chrome-popup','알림이 아니라 새 창이 안 열린다면'),'edge-read-small-text':('chrome-popup','글씨는 편해졌지만 필요한 새 창이 안 열린다면'),'edge-print-webpage':('edge-read-small-text','인쇄 전 웹페이지 글자도 편하게 읽고 싶다면')}
 next_steps['windows-snap-side-by-side']=('windows-screenshot-save-location','나란히 비교한 화면을 기록으로 남겨야 한다면')
 next_steps['windows-delay-screenshot']=('windows-screenshot-save-location','캡처한 이미지가 저장된 위치도 확인하려면')
 next_steps['windows-pin-folder-quick-access']=('windows-hide-recent-files','고정 폴더는 두고 최근 파일만 숨기고 싶다면')
 lookup={a['slug']:a for a in data}
 for slug,(next_slug,reason) in next_steps.items():
  if slug not in lookup or next_slug not in lookup:continue
  f=out/slug/'index.html';s=f.read_text();block='<aside class="next-guide"><span>'+e(reason)+'</span><a href="/'+next_slug+'/">'+e(lookup[next_slug]['title'])+' →</a></aside>'
  s=s.replace('<aside class="note"><h2>화면 이름',block+'<aside class="note"><h2>화면 이름',1);f.write_text(s)
 privacy='<main class="wrap"><article class="article"><h1>개인정보 안내</h1><h2>사이트에서 직접 받는 정보</h2><p>현재 회원가입, 문의 입력 폼, 파일 업로드, 광고 코드와 방문 분석 코드는 사용하지 않습니다. 연습 파일은 기기에 다운로드되며 이 사이트로 업로드되지 않습니다.</p><h2>호스팅과 외부 링크</h2><p>사이트는 ChatGPT Sites에서 호스팅됩니다. 접속 과정에서 호스팅 제공자가 접속 정보나 보안 목적의 쿠키를 처리할 수 있습니다. 외부 공식 도움말이나 운영자 프로필을 열면 해당 서비스의 개인정보 안내가 적용됩니다.</p><p><a href="https://openai.com/policies/privacy-policy/" target="_blank" rel="noopener noreferrer">호스팅 제공자의 개인정보 처리방침</a></p><h2>이메일 문의</h2><p>메일로 문의하면 발신 주소와 작성한 내용이 운영자의 Gmail 계정으로 전달됩니다. 운영자는 답변과 사이트 오류 확인을 위해 해당 내용을 사용합니다. 민감한 개인정보나 회사 내부 자료는 보내지 마세요.</p>'+contact+'<p>문의 내용의 정정·삭제를 요청하려면 위 주소로 연락해 주세요. 광고나 방문 분석을 도입할 경우 안내를 갱신합니다.</p></article></main>'
 info_page('privacy.html','개인정보 안내','직접 수집 기능, ChatGPT Sites 호스팅, 외부 링크와 이메일 문의 시 처리되는 정보에 관해 안내합니다.',privacy)

 # Normalize web navigation, not content, to slash URLs. Existing .html inbound URLs remain resolvable.
 for f in out.rglob('*.html'):
  s=f.read_text();s=s.replace('<a href="'+('../' if f.parent!=out else '')+'editorial.html">콘텐츠 원칙</a>','<a href="/editorial.html">콘텐츠 원칙</a><a href="/feedback.html">오류 제보</a>')
  def normalize(m):
   value=html.unescape(m.group(1));u=urlsplit(value)
   if u.scheme or u.netloc or value.startswith('#'):return m.group(0)
   rel=f.relative_to(out).as_posix();path=posixpath.normpath(posixpath.join('/'+posixpath.dirname(rel),u.path)) if not u.path.startswith('/') else u.path
   if path.endswith('.html'):path=public_path(path)
   return 'href="'+e(path+('?' +u.query if u.query else '')+('#'+u.fragment if u.fragment else ''))+'"'
  s=re.sub(r'href="([^"]*)"',normalize,s);f.write_text(s)
