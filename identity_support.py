"""Public site identity and discovery files, derived from real pages and content."""
from pathlib import Path
import datetime,html,json,shutil
from enhancements import CATEGORIES,published_at

def graph(origin,path,title,description,identity,article=None,listing=None):
 name=identity['site_name'];operator=identity['operator'];person_id=origin+'/#operator'
 website_id=origin+'/#website';brand_id=origin+'/#brand';page_url=origin+path
 person={'@type':'Person','@id':person_id,'name':operator['name'],'url':origin+operator['profile_path'],'description':operator['description'],'sameAs':operator['same_as']}
 brand={'@type':'Brand','@id':brand_id,'name':name,'url':origin+'/','logo':origin+'/brand-mark.png'}
 website={'@type':'WebSite','@id':website_id,'name':name,'url':origin+'/','description':identity['description'],'inLanguage':'ko-KR','publisher':{'@id':person_id},'about':{'@id':brand_id}}
 page={'@type':'WebPage','@id':page_url+'#webpage','url':page_url,'name':title,'description':description,'inLanguage':'ko-KR','isPartOf':{'@id':website_id},'publisher':{'@id':person_id}}
 nodes=[website,brand,person,page]
 if path=='/about':
  page['@type']='AboutPage';page['mainEntity']={'@id':person_id}
 elif path=='/feedback':page['@type']='ContactPage'
 if listing is not None:
  page['@type']='CollectionPage';page['mainEntity']={'@id':page_url+'#guides'}
  nodes.append({'@type':'ItemList','@id':page_url+'#guides','name':title,'numberOfItems':len(listing),'itemListElement':[{'@type':'ListItem','position':i+1,'name':a['title'],'url':origin+'/'+a['slug']+'/'} for i,a in enumerate(listing)]})
 if article:
  article_id=page_url+'#article';page['mainEntity']={'@id':article_id}
  citations=list(dict.fromkeys([article['source']]+[s['url'] for s in article.get('additional_sources',[])]))
  nodes.append({'@type':'Article','@id':article_id,'url':page_url,'mainEntityOfPage':{'@id':page['@id']},'headline':article['title'],'description':article['description'],'inLanguage':'ko-KR','datePublished':article['published_at'],'dateModified':article.get('modified_at',article['published_at']),'author':{'@id':person_id},'publisher':{'@id':person_id},'image':origin+'/'+article.get('share_image','assets/header-guide.png'),'citation':citations,'isPartOf':{'@id':website_id},'articleSection':article['category']})
  cat=CATEGORIES[article['category']][0]
  nodes.append({'@type':'BreadcrumbList','@id':page_url+'#breadcrumbs','itemListElement':[{'@type':'ListItem','position':1,'name':'홈','item':origin+'/'},{'@type':'ListItem','position':2,'name':article['category'],'item':origin+'/'+cat+'/'},{'@type':'ListItem','position':3,'name':article['title'],'item':page_url}]})
 return nodes

def prepare_identity(root,data,identity,origin):
 out=root/'dist';e=lambda value:html.escape(str(value),quote=True)
 for name in ['favicon.png','favicon.ico','apple-touch-icon.png','brand-mark.png']:
  shutil.copy2(root/'design'/name,out/name)
 operator=identity['operator'];profile=out/'about.html';s=profile.read_text()
 panel=('<section id="operator" class="operator-profile"><h2>운영자와 제작 방식</h2>'
        '<img src="/brand-mark.png" width="48" height="48" alt="일하다 막힐 때 사이트 마크" loading="lazy">'
        '<p><strong>개인 운영 사이트</strong></p><p>'+e(operator['description'])+'</p><p>'+e(identity['production_note'])+'</p>'
        '<p><a href="/editorial">콘텐츠 원칙</a></p></section>')
 profile.write_text(s.replace('</article>',panel+'</article>',1))
 for article in data:
  file=out/article['slug']/'index.html';s=file.read_text()
  note=('<aside class="editor-note"><p>운영·발행 책임 <a href="'+e(operator['profile_path'])+'" rel="author">'+e(operator['name'])+'</a></p>'
        '<p>AI를 활용해 공식 자료를 바탕으로 작성·발행한 안내입니다. 직접 실행한 범위와 자료 확인 범위는 이 글의 검증 안내를 확인해 주세요.</p>'
        '<p><a href="/editorial">제작·검증 원칙</a></p></aside>')
  file.write_text(s.replace('<button type="button" data-share-guide>',note+'<button type="button" data-share-guide>',1))
 for file in out.rglob('*.html'):
  s=file.read_text();marker='</div></footer>'
  footer='<p class="operator-link">개인 운영 업무 가이드 · <a href="'+e(operator['profile_path'])+'">운영자와 제작 방식</a></p>'
  file.write_text(s.replace(marker,footer+marker,1))
 # A discovery aid, not crawler authorization or a ranking guarantee.
 lines=['# '+identity['site_name'],'','> '+identity['description'],'',identity['production_note'],'','## 주요 페이지']
 for title,path,desc in [('홈','/','최신 게시글 목록'),('처음이라면 여기부터','/start-here/','처음 맡는 업무에 맞춘 안내 순서'),('운영자와 제작 방식','/about#operator','개인 운영자 정보와 AI 활용 범위'),('콘텐츠 원칙','/editorial','출처·검증과 오류 수정 원칙'),('오류 제보','/feedback','막힌 단계와 사용 환경을 알리는 방법')]:
  lines.append('- ['+title+']('+origin+path+'): '+desc)
 lines+=['','## 업무 분류']
 for category,(slug,title) in CATEGORIES.items():lines.append('- ['+category+']('+origin+'/'+slug+'/): '+title)
 lines+=['','## 업무 해결 가이드']
 for a in sorted(data,key=published_at,reverse=True):lines.append('- ['+a['title']+']('+origin+'/'+a['slug']+'/): '+a['description'])
 lines+=['','## 연락처','- [오류 제보 및 문의]('+origin+'/feedback)','','프로그램 버전·운영체제·표시 언어와 공식 자료 확인 날짜는 각 글에 표시됩니다. 기능 설명은 해당 글의 공식 출처와 함께 확인해 주세요.','']
 (out/'llms.txt').write_text('\n'.join(lines))

