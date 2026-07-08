import os
import random
import time
from datetime import datetime

import requests

GOODS_CODE = "26008972"
PLAY_DATES = ["20260711"]
CHECK_INTERVAL = 60

BOOKING_URL = f"https://tickets.interpark.com/gates/ticket/{GOODS_CODE}?bc=61776&pc=26000472"

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

HEADERS = {
    "sec-ch-ua-platform": '"macOS"',
    "referer": "https://tickets.interpark.com/",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
    "accept": "application/json",
    "sec-ch-ua": '"HeadlessChrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    "accept-language": "ko-KR",
    "sec-ch-ua-mobile": "?0",
}

API_URL = "https://api-ticketfront.interpark.com/v1/goods/{goods_code}/playSeq/PlayDate/{play_date}/ALL"

# {play_date}_{playSeq}_{seatGrade} -> 마지막으로 확인된 remainCnt
last_remain = {}


def log(msg: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def now_ts_ms() -> int:
    return int(time.time() * 1000)


def fetch_remain_seats(goods_code: str, play_date: str) -> list:
    url = API_URL.format(goods_code=goods_code, play_date=play_date)
    resp = requests.get(url, headers=HEADERS, params={"ts": now_ts_ms()}, timeout=10)
    resp.raise_for_status()
    return resp.json().get("data", {}).get("remainSeat", [])


def send_telegram(text: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(
        url,
        data={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=10,
    )
    resp.raise_for_status()


def check_play_date(play_date: str) -> bool:
    seats = fetch_remain_seats(GOODS_CODE, play_date)
    available = []
    changed = False

    for seat in seats:
        key = f"{play_date}_{seat['playSeq']}_{seat['seatGrade']}"
        remain = seat.get("remainCnt", 0)
        prev = last_remain.get(key, 0)

        if remain > 0:
            available.append(seat)
            if remain != prev:
                changed = True

        last_remain[key] = remain

    if available and changed:
        date_fmt = f"{play_date[:4]}.{play_date[4:6]}.{play_date[6:]}"
        lines = [f"\U0001f3ab <b>2026 KBO 올스타전 취소표 발생!</b>", f"날짜: {date_fmt}", ""]
        for seat in available:
            lines.append(f"- {seat['seatGradeName']}: {seat['remainCnt']}석")
        lines.append("")
        lines.append("※ 좌석 구역/열/번호 상세는 로그인 세션이 필요해 조회 불가 (예매 페이지에서 직접 확인)")
        lines.append(BOOKING_URL)
        send_telegram("\n".join(lines))
        return True

    return False


def main() -> None:
    log("인터파크 KBO 올스타전 모니터 시작")

    while True:
        for play_date in PLAY_DATES:
            try:
                if check_play_date(play_date):
                    log(f"{play_date} 취소표 발생 → 텔레그램 알림 전송")
                else:
                    log(f"{play_date} 취소표 없음")
            except requests.RequestException as e:
                log(f"[WARN] {play_date} 조회 실패: {e}")

            time.sleep(random.uniform(1, 3))

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
