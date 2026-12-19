"""Site-wide GA4 integration, inactive until the owner supplies a measurement ID."""
from pathlib import Path
import html,json,re,shutil
from enhancements import public_path

def apply_analytics(root,data):
 config=json.loads((root/'site-config.json').read_text());a=config.get('analytics',{});out=root/'dist'
 shutil.copy2(root/'analytics/analytics.js',out/'analytics.js')
 if not a.get('enabled'):return
 mid=a.get('measurement_id','')
 if not re.fullmatch(r'G-[A-Z0-9]{6,}',mid):raise ValueError('A real GA4 measurement ID is required before activation')
 articles={article['slug']:article for article in data}
 notice='<section class="analytics-privacy"><h2>방문 통계 (Google Analytics 4)</h2><p>사이트 이용 현황과 어떤 글이 도움이 되는지 파악하기 위해 Google Analytics 4(GA4)로 페이지 제목·주소·조회 시점·외부 유입 사이트 주소(상세 경로·검색어·URL 매개변수 제외) 및 서비스가 처리하는 기기·브라우저 등의 방문 정보를 측정합니다. 조회수는 사람 수와 다르며 재방문·새로고침·차단 설정의 영향을 받습니다. 수집 이전의 과거 조회수는 복원되지 않습니다.</p><p>아래 버튼으로 방문 통계를 거부하거나 브라우저의 추적 거부 신호(Do Not Track·Global Privacy Control)를 켠 경우 Google 측정 스크립트를 불러오지 않고 측정을 중단합니다. 거부 선택은 기기에 최대 90일 보관하며 분석 쿠키 만료 기간도 최대 90일로 설정합니다. 개인별 광고 신호나 User ID는 사용하지 않습니다. 접속 정보가 Google에서 처리될 수 있으며 자세한 처리·보관 조건은 Google 안내를 확인해 주세요.</p><p><a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">Google 개인정보처리방침</a> · <a href="https://support.google.com/analytics/answer/6004245" target="_blank" rel="noopener noreferrer">Google Analytics 데이터 보호</a></p><button type="button" data-analytics-preferences>방문 통계 설정 변경</button></section>'
 for f in sorted(out.rglob('*.html')):
  rel=f.relative_to(out).as_posix();path=public_path(rel);s=f.read_text()
  if rel=='privacy.html':
   s=s.replace('</article>',notice+'</article>',1).replace('광고·분석·회원가입·파일 업로드 기능이 없습니다.','회원가입·파일 업로드 기능이 없습니다.')
   s=s.replace('광고 코드와 방문 분석 코드는 사용하지 않습니다.','광고 코드는 사용하지 않습니다. 방문 통계(GA4) 안내와 거부 설정은 아래 내용을 확인해 주세요.')
   tag='<script defer src="/analytics.js" data-measurement-id="'+mid+'" data-track-page="false" data-page-path="/privacy"></script>'
  else:
   article=articles.get(rel.split('/')[0]) if rel.endswith('/index.html') else None
   if article:title=article['title']
   else:
    m=re.search(r'<title>(.*?)</title>',s)
    title=html.unescape(m.group(1)).replace(' · 일하다 막힐 때','') if m else ''
   tag='<script defer src="/analytics.js" data-measurement-id="'+mid+'" data-track-page="true" data-page-path="'+html.escape(path,quote=True)+'" data-page-title="'+html.escape(title,quote=True)+'"></script>'
  s=s.replace('</body>',tag+'</body>')
  s=s.replace('광고 및 방문 분석 미연결','광고 미연결 · 방문 통계(GA4) 운영').replace('현재 광고·제휴 링크·방문 분석 코드는 연결하지 않았습니다.','현재 광고·제휴 링크는 연결하지 않았습니다. 방문 통계(GA4)는 개인정보 안내에서 거부할 수 있습니다.')
  f.write_text(s)
