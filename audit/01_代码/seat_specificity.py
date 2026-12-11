# -*- coding: utf-8 -*-
"""Specificity check: is the Torah enrichment SPECIFIC to seats 4+8, or is the
whole seat distribution shifted? Full seat-by-seat comparison, quoted Torah
scripture vs Ezekiel raw text.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import csv
import json
import re
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from paths import SOURCE
SRC = str(SOURCE)
NIQ = re.compile(r"[\u0591-\u05af\u05b0-\u05bd\u05bf\u05c0-\u05c5\u05c7]")
TOK = re.compile(r"[\u05d0-\u05ea]+")
V = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
     "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
     "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}
SEAT_NAME = {0: "归零/大卫之约", 1: "独一", 2: "约瑟", 3: "三一/差一步", 4: "门(基督)",
             5: "虚空/假先知", 6: "人/巴别", 7: "真理", 8: "复活(基督)", 9: "痛苦/律法",
             10: "戏服", 11: "假光", 12: "骗子", 13: "拒绝/爱"}


def gem(w):
    return sum(V.get(c, 0) for c in w)


def main():
    lines = open(SRC, encoding="utf-8").read().split("\n")
    quote_pat = re.compile(r"原文|^\s*\d+:\d+|窄门通道译本|\[.*\]|【")
    # Segment on the full canonical sequence, then keep only the five Torah books.
    # Using only five bounds would let 申命记 run to EOF and absorb 约书亚记/士师记.
    ALL_BOOKS = ["创世记", "出埃及记", "利未记", "民数记", "申命记", "约书亚记", "士师记"]
    TORAH = set(ALL_BOOKS[:5])
    starts = {}; lo = 0
    for b in ALL_BOOKS:
        for i in range(lo, len(lines)):
            if lines[i].strip().startswith(b):
                starts[b] = i; lo = i + 1; break
    bounds = sorted(starts.items(), key=lambda x: x[1])
    cur = None; bi = 0
    t_seats = Counter()
    for i, ln in enumerate(lines):
        if bi < len(bounds) and i >= bounds[bi][1]:
            cur = bounds[bi][0]; bi += 1
        if cur not in TORAH or not quote_pat.search(ln):
            continue
        for w in TOK.findall(NIQ.sub("", ln)):
            t_seats[gem(w) % 14] += 1
    # ezekiel seat counts (CSV's own English names; 4 = "Gate")
    ez_seats = Counter()
    with open(os.path.join(_BASE, "..", "..", "data", "ezekiel_words.csv"), encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            m = {"Zero": 0, "Unique": 1, "Joseph": 2, "One-step": 3, "Gate": 4, "I/Void": 5,
                 "Man/Babel": 6, "Truth": 7, "Resurrection": 8, "Suffering/Law": 9,
                 "Costume": 10, "False Light": 11, "Deceiver": 12, "Refusal/Love": 13}
            ez_seats[m[row["seat"].strip()]] += 1

    tn, en = sum(t_seats.values()), sum(ez_seats.values())
    print(f"=== 座位分布逐位对比（托拉引文 n={tn} vs 以西结原文 n={en}）===")
    print(f"{'座位':<16}{'托拉%':<9}{'以西结%':<9}{'倍数':<7}")
    for s in range(14):
        pt, pe = t_seats[s] / tn, ez_seats[s] / en
        star = " ★" if s in (4, 8) else ""
        print(f"{s} {SEAT_NAME[s]:<12}{pt*100:>6.2f}%  {pe*100:>6.2f}%  {pt/pe:>5.2f}x{star}")
    # uniform expectation
    print(f"\n  均匀期望: {100/14:.2f}% 每座位")
    t48 = (t_seats[4] + t_seats[8]) / tn
    e48 = (ez_seats[4] + ez_seats[8]) / en
    print(f"  4+8 合计: 托拉 {t48*100:.2f}% vs 以西结 {e48*100:.2f}% vs 均匀 {200/14:.2f}%")
    others_t = 1 - t48; others_e = 1 - e48
    print(f"  其余12座: 托拉均 {others_t*100/12:.2f}% vs 以西结均 {others_e*100/12:.2f}%")

    json.dump({"torah_n": tn, "ezekiel_n": en,
               "torah_seat_share": {s: t_seats[s] / tn for s in range(14)},
               "ezekiel_seat_share": {s: ez_seats[s] / en for s in range(14)},
               "ratio_4_8": {"torah": t48, "ezekiel": e48},
               "ratio_range": [min(t_seats[s] / tn / (ez_seats[s] / en) for s in range(14)),
                               max(t_seats[s] / tn / (ez_seats[s] / en) for s in range(14))],
               "note": "托拉侧为引文原文；分段基于全部七书边界，避免申命记段延伸吞并约书亚记/士师记"},
              open(os.path.join(_BASE, "..", "02_数据", "seat_specificity.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n  saved -> 02_数据/seat_specificity.json")


if __name__ == "__main__":
    main()
