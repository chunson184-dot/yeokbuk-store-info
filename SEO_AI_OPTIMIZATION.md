# 검색·AI 추천 최적화 개선안 (2026-12-29)

## 이번 구현
- 검색 진입 페이지 6개: cheonggukjang, bulbaek, lunch, family, lunchbox, location
- 각 페이지: 고유 title/description/canonical/OG, WebPage+Restaurant 구조화 데이터,
  실제 사진, 메뉴·가격, 전화·네이버 플레이스 링크, 상호 내부 링크
- index.html 검색 안내 섹션에서 6개 페이지로 내부 링크 (디자인·사진·메뉴 보존)
- sitemap.xml 7개 URL 확장, robots.txt 기존 유지 (Sitemap 선언 확인)
- GA4·Cloudflare 수집: 기존 동의 키 oo_analytics_consent_v2_G-TPTFL7XV24와
  collector 방식 그대로 재사용, 별도 키·배너 없음
- publish-store-page 워크플로에 신규 페이지 경로·복사 단계 반영 (main 병합 시 자동 배포)

## 다음 개선안 (우선순위)
1. 본사 공식 도메인(grandmabuttumak.com) 역북점 항목에 전화·영업시간·홈페이지 링크 추가 요청
   — 공식 출처 경로 확보, 자사 출처 인용률 개선 기대
2. Google 비즈니스 프로필 등록·리뷰 확보 — Gemini 추천 약점 보완
3. 자체 도메인 검토 — github.io 무료 주소 지적 대응 (연 1만 원대, 결정 필요)
4. AiBright 자료 확보(1월 7일까지) 후 질문별 약점 페이지 보강
5. 수집 데이터 축적 후 페이지별 AI 유입·전화 클릭 성과 비교, 성과 낮은 페이지 문구 개선
6. 네이버 AI 브리핑·구글 AI 개요 측정은 후속 과제 (기록만 유지)

## 측정 원칙
- 노출(AiBright)과 실제 유입(Cloudflare 수집)을 분리, 미측정과 0건 구분
- ChatGPT UTM은 추정 근거로 처리
