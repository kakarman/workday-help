# SEO・広告 公開手順 / 공개 전 연결 안내

현재: 비공개 검토. public_indexing=false, 광고 off, 제휴 링크 없음.
구글 검색 노출·AI 인용·광고 승인을 보장하지 않습니다. GEO 전용 비법 파일이나 숨김 텍스트는 사용하지 않습니다.

## 구현
- 서버에서 전달되는 정적 HTML 본문, 페이지별 canonical·OG·설명
- 본문과 일치하는 Article·BreadcrumbList·WebSite JSON-LD
- 작성자·AI 활용·자료 확인 날짜, 공식 출처, 요약 답변, 목차·단계 앵커
- 사이트맵·RSS·robots 생성: 검토 모드에서는 사이트맵/RSS 글 목록 비움
- 광고는 해결 단계 뒤와 글 끝의 두 위치. 다운로드 버튼 앞뒤에는 배치하지 않음
- 비활성 상태에서는 광고 스크립트·광고 상자·가짜 ads.txt 생성 안 함
- 쿠팡 링크 등록 글에만 수수료 안내와 sponsored/nofollow 표시

## 공개 순서
1. 실제 공개 주소와 호스팅의 광고 스크립트·도메인 지원 조건 확인.
2. 접근 권한을 사용자가 원하는 공개 범위로 변경. 현재는 변경하지 않음.
3. site-config.json origin 확정. google/naver 소유 확인 코드를 verification에 입력.
4. public_indexing=true로 변경하고 빌드. canonical·사이트맵·RSS·robots를 공개 주소에서 확인.
5. Search Console과 네이버 서치어드바이저에서 소유 확인 후 sitemap.xml과 rss.xml 제출.
6. 수집·색인·노출·클릭을 관찰하고 내용 보강. 글 수만 채우는 자동 발행 금지.
7. 애드센스 승인과 실제 게시자·광고 단위 ID 확보 후 ads 설정. 개인정보 안내·지역별 동의 요건과 호스팅 지원을 먼저 확인. 광고 설정은 사전 준비일 뿐 실제 계정과의 통합 검증 전.
8. 제휴 링크는 관련 글 slug 아래에 label/url로 추가. 운영정책의 최신 수수료 안내 문구 확인.

## 비용
현재 외부 유료 서비스를 연결하지 않음. 검색 콘솔·광고 가입·본인 인증·지급 정보는 소유자가 진행.

## 근거
https://developers.google.com/search/docs/appearance/ai-features
https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
https://searchadvisor.naver.com/guide/seo-basic-robots
https://searchadvisor.naver.com/guide/request-feed
https://support.google.com/adsense/answer/1346295
