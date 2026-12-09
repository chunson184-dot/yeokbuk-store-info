# ONLY ONE Stage 1 — 실제 AI 검색 발견 경로 개통

**범위**: 할머니의 부뚜막 역북점의 공개 페이지 기술적 접근성 검사 + Bing IndexNow 변경 알림. 검색 순위·추천 보장은 절대 아님.

## 실제 실행
- 공개 페이지 주소: `https://chunson184-dot.github.io/yeokbuk-store-info/`
- GitHub Pages 게시 성공 뒤 자동검사(`workflow_run`), 매일 10:42 KST 재감사(`schedule`).
- `scripts/discovery_gate.py`: HTML 200, canonical, 실제 12개 메뉴/가격 구조화 데이터, 실제 사진 5장 원본 SHA-256, 공개 사이트맵, 올바른 **호스트 루트** `https://chunson184-dot.github.io/robots.txt`의 `OAI-SearchBot`/Googlebot/bingbot 제한 검사.
- `scripts/indexnow_notify.py`: 게시 성공 이후에만 `https://www.bing.com/indexnow`에 **우리 페이지 URL 단 하나** 신고. 키 파일은 `/yeokbuk-store-info/<key>.txt`에 게시하고 `keyLocation`을 명시. 자동 주기 반복 신고 금지.
- 실행 증거: GitHub Actions `ONLY ONE discoverability and IndexNow evidence`의 `only-one-discovery-evidence` 아티팩트. `PASS_DISCOVERY_READY_NOT_INDEXED`는 **접근 가능성 검증**이고, 실제 검색 색인이나 AI 추천 성공이 아님.

## 원본 보호
메뉴·가격, 실제 사진 5개, 비공개 ONLY ONE 엔진, 네이버 플레이스 설정을 변경하지 않는다. 보상형 리뷰나 클릭을 생성하지 않는다. 가짜 측정값을 만들지 않는다.

## 계정 연결이 필요한 별도 단계
- Google Search Console: **URL-prefix 속성** `https://chunson184-dot.github.io/yeokbuk-store-info/`을 등록한다. 사용자 Google 계정에서 소유확인 수단(HTML 태그 또는 파일)을 발급받으면 승인받아 GitHub 쪽에 등록하고, `https://chunson184-dot.github.io/yeokbuk-store-info/sitemap.xml`을 제출한다.
- Bing Webmaster Tools: 사이트 소유확인 후 IndexNow 접수/색인 보고서를 점검한다.
- 검색로봇 실제 방문 로그와 ChatGPT 추천 실측은 GitHub Pages가 공개하지 않는다. "접근 허용"은 "실제 방문" 또는 "추천 포함"과 다르다.

## QA
- PASS: 사용자 제공 사진 bytes/hash 불변, HTML·구조화 데이터·사이트맵 정상, 호스트 루트 robots 차단 없음, 실 사이트 HTTP 200, IndexNow 키 공개 접근 확인.
- HOLD: 접속 불가/오류 등 불확실성, 검색 색인/봇 방문/추천 미측정.
- FAIL: 실제 사진/메뉴 변조, 검색 `noindex`, canonical 불일치, OAI-SearchBot 차단 확인, 사이트맵 불일치.

### 공식 문서
- OpenAI Bots: https://developers.openai.com/api/docs/bots
- Google sitemap: https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- Bing IndexNow: https://www.bing.com/indexnow/getstarted
- IndexNow keyLocation: https://www.indexnow.org/faq
