#!/usr/bin/env python3
"""Generate festivals.ics: 二十四节气 + 传统/公历/外来节日.

Range rule: past 5 years + current year + future 4 years (10 years total),
based on the current year in Asia/Shanghai. E.g. run in 2027 -> 2022-2031.

Override the base year for the initial seed file with FESTIVAL_BASE_YEAR,
e.g. FESTIVAL_BASE_YEAR=2027 python3 generate.py  (covers 2022-2031 even
when run in late 2026). Scheduled runs use no override.

Dependencies: sxtwl (solar terms), lunardate (lunar calendar).
No 调休上班 days, no birthdays.

数据口径：二十四节气与中国农历节日以中国科学院紫金山天文台历书
（《中国天文年历》）为准；生成结果已用香港天文台公历农历对照表
（hko.gov.hk T{year}c.txt）逐年核验。
注意：sxtwl.JD2DD 返回的已经是北京时间（UTC+8），切勿再加 8 小时，
否则晚间交节的节气会被推到次日（2026-12-25 修复此 bug）。
"""
import datetime
import os
import uuid
import zoneinfo

import sxtwl
from lunardate import LunarDate

# sxtwl jieqi index order
JIEQI = ["冬至", "小寒", "大寒", "立春", "雨水", "惊蛰", "春分", "清明",
         "谷雨", "立夏", "小满", "芒种", "夏至", "小暑", "大暑", "立秋",
         "处暑", "白露", "秋分", "寒露", "霜降", "立冬", "小雪", "大雪"]

LUNAR_FESTIVALS = [("春节", 1, 1), ("元宵节", 1, 15), ("端午节", 5, 5),
                   ("七夕节", 7, 7), ("中元节", 7, 15), ("中秋节", 8, 15),
                   ("重阳节", 9, 9)]
# 腊八/小年: take the occurrence that falls inside the Gregorian year
LUNAR_YEAR_END = [("腊八节", 12, 8), ("北方小年", 12, 23), ("南方小年", 12, 24)]

FIXED_FESTIVALS = [("元旦", 1, 1), ("妇女节", 3, 8), ("植树节", 3, 12),
                   ("劳动节", 5, 1), ("青年节", 5, 4), ("儿童节", 6, 1),
                   ("建党节", 7, 1), ("建军节", 8, 1),
                   ("中国人民抗日战争胜利纪念日", 9, 3), ("教师节", 9, 10),
                   ("国庆节", 10, 1), ("南京大屠杀死难者国家公祭日", 12, 13)]

FOREIGN_FIXED = [("情人节", 2, 14), ("愚人节", 4, 1), ("万圣节", 10, 31),
                 ("平安夜", 12, 24), ("圣诞节", 12, 25)]


def solar_terms(year):
    """All 24 solar terms falling inside the Gregorian year (CST dates)."""
    terms = {}
    for y in (year - 1, year):
        for item in sxtwl.getJieQiByYear(y):
            d = sxtwl.JD2DD(item.jd)
            # JD2DD already returns Beijing time (UTC+8); do NOT add 8h.
            dt = datetime.datetime(d.Y, d.M, d.D, int(d.h), int(d.m), int(d.s))
            if dt.year == year:
                terms[JIEQI[item.jqIndex]] = dt.date()
    assert len(terms) == 24, f"{year}: expected 24 solar terms, got {len(terms)}"
    return terms


def nth_weekday(year, month, weekday, n):
    """weekday: Mon=0 .. Sun=6."""
    first = datetime.date(year, month, 1)
    return first + datetime.timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def events_for_year(year):
    events = []  # (title, date, category)
    terms = solar_terms(year)
    for name, date in terms.items():
        events.append((name, date, "二十四节气"))
    for name, month, day in LUNAR_FESTIVALS:
        events.append((name, LunarDate(year, month, day).to_solar_date(), "传统节日"))
    events.append(("清明节", terms["清明"], "传统节日"))
    events.append(("除夕",
                   LunarDate(year, 1, 1).to_solar_date() - datetime.timedelta(days=1),
                   "传统节日"))
    for name, month, day in LUNAR_YEAR_END:
        for lunar_year in (year - 1, year):
            date = LunarDate(lunar_year, month, day).to_solar_date()
            if date.year == year:
                events.append((name, date, "传统节日"))
    for name, month, day in FIXED_FESTIVALS:
        events.append((name, datetime.date(year, month, day), "公历节日"))
    events.append(("母亲节", nth_weekday(year, 5, 6, 2), "公历节日"))   # 5月第2个周日
    events.append(("父亲节", nth_weekday(year, 6, 6, 3), "公历节日"))   # 6月第3个周日
    for name, month, day in FOREIGN_FIXED:
        events.append((name, datetime.date(year, month, day), "外来节日"))
    events.append(("感恩节", nth_weekday(year, 11, 3, 4), "外来节日"))  # 11月第4个周四
    return events


def build_ics(base_year):
    years = range(base_year - 5, base_year + 5)  # past 5 + current + future 4
    events = []
    for year in years:
        events.extend(events_for_year(year))
    events.sort(key=lambda e: (e[1], e[0]))

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Lulu//Festivals//CN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:中国大陆节日（修订版）",
        "X-WR-TIMEZONE:Asia/Shanghai",
        "REFRESH-INTERVAL;VALUE=DURATION:P7D",
        "X-PUBLISHED-TTL:P7D",
    ]
    for title, start, category in events:
        uid = uuid.uuid5(uuid.NAMESPACE_URL, f"{title}{start}")
        lines += [
            "BEGIN:VEVENT",
            f"UID:{uid}@lulu",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{start:%Y%m%d}",
            f"DTEND;VALUE=DATE:{start + datetime.timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{title}",
            f"DESCRIPTION:{category}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n", len(events), (years.start, years.stop - 1)


def main():
    override = os.environ.get("FESTIVAL_BASE_YEAR")
    if override:
        base_year = int(override)
    else:
        base_year = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Shanghai")).year
    ics, count, span = build_ics(base_year)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "festivals.ics")
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write(ics)
    print(f"base_year={base_year} range={span[0]}-{span[1]} events={count} -> {out}")


if __name__ == "__main__":
    main()
