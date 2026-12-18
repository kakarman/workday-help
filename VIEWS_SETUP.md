# 공개 누적 조회수
- Supabase: workday-help-views (서울, Free), project axxasdizxopfhvzqwmwu.
- 기존 visionos 프로젝트와 분리. Sites는 정적 배포 그대로 유지.
- 공개 publishable key만 site-config.json에 사용. secret/service_role 키를 소스나 브라우저에 넣지 않는다.
- Edge Function article-views는 자체 publishable key 확인, Origin 제한, 글 slug 검증 후 서비스 권한으로 기록한다.
- SQL 함수는 SECURITY INVOKER이며 service_role만 실행 가능. anon/authenticated의 테이블 직접 접근은 차단.
- 동시 증가 atomic upsert. HMAC(IP+slug)으로 1분 내 중복 억제. 원본 IP 저장 없음. 임시 키는 1분 TTL, 다음 POST에서 물리 정리.
- 브라우저에서 쿠키/localStorage 방문자 식별자를 만들지 않으며 GA4와 독립. 사람 수가 아닌 참고용 조회수.
- 목록/카테고리 GET은 집계하지 않고, 실제 글이 표시될 때 페이지당 POST 1회.
- 새 글은 build.py가 dist/view-articles.json에 포함하므로 Edge Function 재배포 불필요. 등록 목록은 서버에서 5분 캐시.
- 무료 프로젝트는 저활동 7일 기준으로 자동 일시정지될 수 있다. 불가용 시 숫자를 0으로 꾸미지 않고 조회수 —을 유지.
- 클라이언트 키/Origin 제한은 로그인 인증이나 완벽한 봇 방어가 아니다. 공개 카운터는 조작 방지가 제한적인 운영 참고 수치다.

