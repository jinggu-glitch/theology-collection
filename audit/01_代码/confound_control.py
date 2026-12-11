# -*- coding: utf-8 -*-
"""CONFOUND CONTROL: ezekiel_words.csv is RAW biblical text; 底经.txt is the
system's COMMENTARY (quoted verses + analysis). Control: restrict the Torah
side to QUOTED SCRIPTURE ONLY (lines carrying 原文/引文 Hebrew), then re-run
the seat 4+8 comparison against Ezekiel's raw text.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import csv
import json
import re
import sys
from collections import Counter

import numpy as np
from scipy import stats as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from book_stratification import parse_books, BOOKS

from paths import SOURCE
SRC = str(SOURCE)
OUT = os.path.join(_BASE, "..", "02_数据", "confound_control.json")
TORAH = {"创世记", "出埃及记", "利未记", "民数记", "申命记"}
NIQ = re.compile(r"[\u0591-\u05af\u05b0-\u05bd\u05bf\u05c0-\u05c5\u05c7]")
TOK = re.compile(r"[\u05d0-\u05ea]+")
V = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
     "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
     "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}


def gem(w):
    return sum(V.get(c, 0) for c in w)


def main():
    lines = open(SRC, encoding="utf-8").read().split("\n")
    # quoted-scripture lines: carry 原文/引文/章:节 markers with Hebrew
    quote_pat = re.compile(r"原文|^\s*\d+:\d+|窄门通道译本|\[.*\]|【")
    per_q = {b: Counter() for b in BOOKS}
    per_all = {b: Counter() for b in BOOKS}
    starts = {}
    lo = 0
    for b in BOOKS:
        for i in range(lo, len(lines)):
            if lines[i].strip().startswith(b):
                starts[b] = i; lo = i + 1; break
    bounds = sorted(starts.items(), key=lambda x: x[1])
    cur = None; bi = 0
    for i, ln in enumerate(lines):
        if bi < len(bounds) and i >= bounds[bi][1]:
            cur = bounds[bi][0]; bi += 1
        if cur is None:
            continue
        clean = NIQ.sub("", ln)
        toks = TOK.findall(clean)
        for w in toks:
            per_all[cur][w] += 1
        if quote_pat.search(ln):
            for w in toks:
                per_q[cur][w] += 1

    # Ezekiel raw
    ez_hits, ez_n = 0, 0
    with open(os.path.join(_BASE, "..", "..", "data", "ezekiel_words.csv"), encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ez_n += 1
            if row["seat"].strip() in ("Gate", "Resurrection"):
                ez_hits += 1
    pe = ez_hits / ez_n

    for tag, per in (("全部希伯来（引文+评注）", per_all), ("仅引文原文", per_q)):
        print(f"\n=== {tag} ===")
        t_hits = t_n = 0
        rows = {}
        # sorted(): TORAH is a set, whose string iteration order is hash-randomised;
        # unsorted, the per_book key order would differ between runs.
        for b in sorted(TORAH):
            h = sum(c for w, c in per[b].items() if gem(w) % 14 in (4, 8))
            n = sum(per[b].values())
            if n:
                rows[b] = h / n
                t_hits += h; t_n += n
        pt = t_hits / t_n
        print(f"  托拉池: {t_hits}/{t_n} = {pt:.4f} vs 以西结 {pe:.4f}（{pt/pe:.2f}x）")
        pp = (t_hits + ez_hits) / (t_n + ez_n)
        se = np.sqrt(pp * (1 - pp) * (1 / t_n + 1 / ez_n))
        z = (pt - pe) / se
        p = float(2 * (1 - st.norm.cdf(abs(z))))
        print(f"  z = {z:.2f}, p = {p:.2e} -> {'显著' if p < 0.05 else '不显著'}")
        for b in BOOKS:
            if b in rows:
                tag2 = "[托拉]" if b in TORAH else "[对照]"
                print(f"    {b:<8} {rows[b]:.4f} {tag2}")
        if tag.startswith("仅"):
            json.dump({"quoted_torah_frac": pt, "ezekiel_frac": pe, "z": float(z), "p": p,
                       "per_book": rows}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nsaved -> {OUT}")


if __name__ == "__main__":
    main()
