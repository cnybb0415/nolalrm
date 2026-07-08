# 인터파크 취소표 알림 봇 (2026 KBO 올스타전)

## 대상 공연
- goodsCode: `26008972`
- 공연명: 2026 KBO 올스타전
- 일시: 2026.07.11 (토) / 잠실야구장
- 예매 링크: https://tickets.interpark.com/gates/ticket/26008972?bc=61776&pc=26000472

goodsCode는 `https://api-ticketfront.interpark.com/v1/goods/{code}/summary` 응답의
`goodsName`/`playStartDate`로 직접 확인해서 확정한 값 (26000472, 61776은 오답이었음).

## 배포 방식
**GitHub Actions가 아니라 오라클 클라우드 서버에서 nohup으로 상시 실행**하는 방식으로 결정함
(기존 YES24 모니터와 동일한 스타일). `monitor.py`는 `CHECK_INTERVAL`(기본 60초)마다
`data.remainSeat` 배열을 확인해서, 좌석등급 중 `remainCnt > 0`인 게 있고 값이 바뀌었을 때만
디스코드로 알림을 보냄 (같은 상태 반복 알림/스팸 방지, 인메모리 상태 비교).

- 서버: 168.107.54.204, ubuntu 계정, SSH
- 알림: 디스코드 웹훅 (`DISCORD_WEBHOOK_URL` 환경변수)
- 인터파크 요청 헤더: curl로 확인한 `sec-ch-ua` 계열 필수 (없으면 403)

## 남은 작업 (TODO)
1. **오라클 서버 SSH 접속** (로컬에 키가 없어서 아직 못 함 — 집 PC에서 진행 예정)
2. 서버에서 이 repo clone
   ```bash
   git clone https://github.com/cnybb0415/nolalrm.git
   cd nolalrm
   pip install -r requirements.txt
   ```
3. 디스코드 웹훅 URL 발급 (채널 설정 → 연동 → 웹훅 → URL 복사)
4. nohup으로 상시 실행
   ```bash
   export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
   nohup python3 monitor.py > monitor.log 2>&1 &
   ```
5. 로그 확인: `tail -f monitor.log`
6. 기존 YES24 모니터 스크립트 위치 확인 후 로깅 포맷/구조 스타일 맞춰서 다듬기 (아직 못 봄)
7. **2026-07-11 경기 종료 후 프로세스 종료** (`pkill -f monitor.py` 등, 계속 안 켜두기)

## 알려진 제약
- 좌석 구역/열/번호 상세는 로그인 세션이 필요해 API로 조회 불가 (좌석등급/잔여수만 알림에 포함)
- `remainSeat` 배열은 매진 상태에서도 항상 25개 항목이 채워져 있고 각 `remainCnt`만 0 — "배열이 비어있지 않으면"이 아니라 "remainCnt > 0인 항목이 있으면"으로 판단해야 함
