#!/usr/bin/env python3
"""한국 민법 기간 계산기 (민법 제157조 초일 불산입, 제160조 역에 의한 계산, 제161조 말일이 토요일·공휴일이면 익일 만료).

사용법:
  python3 kr_deadline.py 시작일 기간            예) python3 kr_deadline.py 2027-04-30 3m
  기간 단위: d(일) w(주) m(개월) y(년).  --include-first 를 붙이면 초일 산입(0시 시작 등).
  python3 kr_deadline.py --window 만기일 6m 2m   예) 갱신요구 가능 기간: 만기 6개월 전 ~ 2개월 전
출력: 만료일(요일), 휴일 연장 여부, 근거.
공휴일 데이터: 2026-12 ~ 2027-12 (우주항공청 2027년 월력요항 기준). 범위 밖 날짜는 공휴일을 직접 확인해야 한다고 경고한다.
"""
import sys, datetime as dt, calendar

HOLIDAYS = {
    "2026-12-25": "성탄절",
    "2027-01-01": "신정",
    "2027-02-06": "설날 연휴", "2027-02-07": "설날", "2027-02-08": "설날 연휴", "2027-02-09": "대체공휴일(설날)",
    "2027-03-01": "삼일절",
    "2027-05-01": "노동절", "2027-05-03": "대체공휴일(노동절)",
    "2027-05-05": "어린이날", "2027-05-13": "부처님오신날",
    "2027-06-06": "현충일",
    "2027-07-17": "제헌절", "2027-07-19": "대체공휴일(제헌절)",
    "2027-08-15": "광복절", "2027-08-16": "대체공휴일(광복절)",
    "2027-09-14": "추석 연휴", "2027-09-15": "추석", "2027-09-16": "추석 연휴",
    "2027-10-03": "개천절", "2027-10-04": "대체공휴일(개천절)",
    "2027-10-09": "한글날", "2027-10-11": "대체공휴일(한글날)",
    "2027-12-25": "성탄절", "2027-12-27": "대체공휴일(성탄절)",
}
COVER_FROM, COVER_TO = dt.date(2026, 12, 1), dt.date(2027, 12, 31)
WD = "월화수목금토일"

def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year; m += 1
    last = calendar.monthrange(y, m)[1]
    return d.replace(year=y, month=m, day=min(d.day, last)), d.day > last

def end_date(start, n, unit, include_first=False):
    base = start if include_first else start + dt.timedelta(days=1)  # 기산일
    if unit == "d": end = base + dt.timedelta(days=n - 1)
    elif unit == "w": end = base + dt.timedelta(days=7 * n - 1)
    else:
        months = n * 12 if unit == "y" else n
        same, overflow = add_months(base, months)
        end = same if overflow else same - dt.timedelta(days=1)  # 해당일 없으면 그 달 말일, 있으면 전일
    return end

def roll(end):
    notes, d = [], end
    while d.weekday() == 5 or d.weekday() == 6 or d.isoformat() in HOLIDAYS:
        notes.append(f"{d} ({WD[d.weekday()]}) {HOLIDAYS.get(d.isoformat(), '토요일' if d.weekday()==5 else '일요일')}")
        d += dt.timedelta(days=1)
    return d, notes

def fmt(d): return f"{d.isoformat()} ({WD[d.weekday()]})"

def warn(*ds):
    out = [d for d in ds if not (COVER_FROM <= d <= COVER_TO)]
    return "※ 공휴일 데이터 범위(2026-12~2027-12) 밖 날짜가 있어 공휴일을 직접 확인하세요." if out else ""

def parse(p):
    return int(p[:-1]), p[-1]

def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return
    if a[0] == "--window":
        exp = dt.date.fromisoformat(a[1]); fn, fu = parse(a[2]); tn, tu = parse(a[3])
        start, _ = add_months(exp, -fn) if fu == "m" else (exp - dt.timedelta(days=fn), 0)
        last, _ = add_months(exp, -tn) if tu == "m" else (exp - dt.timedelta(days=tn), 0)
        print(f"만기일: {fmt(exp)}\n가능 기간(개략): {fmt(start)} ~ {fmt(last)} 전후\n※ '전'의 정확한 경계일은 해석 여지가 있으니 여유 있게 앞당겨 행사하세요. {warn(start, last)}")
        return
    start = dt.date.fromisoformat(a[0]); n, unit = parse(a[1]); inc = "--include-first" in a
    raw = end_date(start, n, unit, inc); final, notes = roll(raw)
    print(f"시작일: {fmt(start)} / 기간: {a[1]} / 초일 {'산입' if inc else '불산입'}")
    print(f"계산상 말일: {fmt(raw)}")
    if notes: print("말일이 토요일·공휴일이라 연장: " + " → ".join(notes))
    print(f"만료일: {fmt(final)} (이 날까지)")
    print("근거: 민법 제157조·제160조·제161조. 개별 법령에 특칙이 있으면 그에 따름.", warn(start, raw, final))

if __name__ == "__main__":
    main(sys.argv[1:])
