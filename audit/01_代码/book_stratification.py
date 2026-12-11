# -*- coding: utf-8 -*-
"""Book-level stratification: per-book centers, alignments, determinacy,
and the trajectory of centers across the seven books.

Forward-only book tracking: a backward mention of an earlier book inside a
later section (e.g. 创世记第一章 quoted inside 出埃及记) does not switch books.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import re
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from valence_algebra import meet_valence
from analyze_center import cos_matrix

from paths import SOURCE
SRC = str(SOURCE)
OUT = os.path.join(_BASE, "..", "02_数据", "book_stratification.json")
BOOKS = ["创世记", "出埃及记", "利未记", "民数记", "申命记", "约书亚记", "士师记"]
NIQ = re.compile(r"[\u0591-\u05af\u05b0-\u05bd\u05bf\u05c0-\u05c5\u05c7]")
TOK = re.compile(r"[\u05d0-\u05ea]+")


def parse_books():
    lines = open(SRC, encoding="utf-8").read().split("\n")
    # canonical order; each book's start = first line-start occurrence AFTER the
    # previous book's start (so inline back-references can't open a segment early)
    starts = {}
    lo = 0
    for b in BOOKS:
        for i in range(lo, len(lines)):
            if lines[i].strip().startswith(b):
                starts[b] = i
                lo = i + 1
                break
    bounds = sorted(starts.items(), key=lambda x: x[1])
    # assign each line to a book (forward-only within canonical order)
    line_book = [None] * len(lines)
    cur = None; bi = 0
    for i in range(len(lines)):
        if bi < len(bounds) and i >= bounds[bi][1]:
            cur = bounds[bi][0]; bi += 1
        line_book[i] = cur
    # tokens per book
    per = {b: Counter() for b in BOOKS}
    for i, ln in enumerate(lines):
        b = line_book[i]
        if b is None:
            continue
        clean = NIQ.sub("", ln)
        for w in TOK.findall(clean):
            per[b][w] += 1
    return per, bounds


def valence_of(G):
    return meet_valence(G, GV._factorize(G))[0]


def main():
    per, bounds = parse_books()
    print("=== 书卷分段 ===")
    for b, i in bounds:
        n_tok = sum(per[b].values())
        print(f"  {b:6s} 起于行 {i:6d}  token {n_tok:5d}  词型 {len(per[b]):4d}")

    names, E = [], []
    for name, heb, G in GV.ENTITIES:
        names.append(name); E.append(valence_of(G))
    E = np.array(E)

    def center(freq_counter, weighted):
        Gs = np.array([GV.__dict__ and sum(GV_VAL[c] for c in w) for w in freq_counter])
        X = np.array([valence_of(G) for G in Gs])
        w = np.array([freq_counter[w] for w in freq_counter], dtype=float)
        if weighted:
            return (X * w[:, None]).sum(axis=0) / w.sum(), X, w
        return X.mean(axis=0), X, w

    report = {}
    print("\n=== 各书卷中心（token 级）===")
    print(f"{'书卷':<8}{'#1':<10}{'#2':<10}{'#3':<10}{'基督名次':<8}{'基督cos':<8}{'边际':<8}")
    traj = []
    for b in BOOKS:
        if not per[b]:
            continue
        cen, X, w = center(per[b], True)
        a = {nm: float(cos_matrix(cen.reshape(1, -1), E[i:i + 1])[0, 0]) for i, nm in enumerate(names)}
        top = sorted(a.items(), key=lambda x: -x[1])
        christ_rank = [k for k, _ in top].index("耶稣") + 1
        margin = top[0][1] - top[1][1]
        traj.append({"book": b, "top": top[0][0], "christ_rank": christ_rank,
                     "margin": margin, "christ_cos": a["耶稣"], "n_tokens": int(w.sum())})
        print(f"{b:<8}{top[0][0]:<10}{top[1][0]:<10}{top[2][0]:<10}{christ_rank:<10}{a['耶稣']:<10.4f}{margin:<10.4f}")
        report[b] = {"align_token": a, "top": top[:5], "christ_rank": christ_rank,
                     "margin": margin, "n_tokens": int(w.sum()), "n_types": len(per[b])}

    # per-book bootstrap determinacy (token level)
    print("\n=== 各书卷可判定性（token 级自助法 n=300）===")
    rng = np.random.default_rng(21)
    for b in BOOKS:
        if not per[b]:
            continue
        cen, X, w = center(per[b], True)
        ms = []
        for _ in range(300):
            idx = rng.integers(0, len(X), len(X))
            wb = w[idx]; Xb = X[idx]
            c = (Xb * wb[:, None]).sum(axis=0) / wb.sum()
            a = {nm: float(cos_matrix(c.reshape(1, -1), E[i:i + 1])[0, 0]) for i, nm in enumerate(names)}
            s = sorted(a.values(), reverse=True)
            ms.append(s[0] - s[1])
        ms = np.array(ms)
        ci_hi = float(np.percentile(ms, 97.5))
        top = sorted(report[b]["align_token"].items(), key=lambda x: -x[1])
        m = top[0][1] - top[1][1]
        det = m > ci_hi
        report[b]["determinate"] = bool(det)
        report[b]["bootstrap_ci95_hi"] = ci_hi
        print(f"  {b:<8} 边际 {m:.4f} vs CI95上界 {ci_hi:.4f} -> {'DETERMINATE' if det else 'undetermined'}（#1={top[0][0]}）")

    # trajectory summary
    print("\n=== 中心轨迹（七书连贯读）===")
    for t in traj:
        bar = "基督" if t["top"] in ("耶稣", "弥赛亚", "基督因子") else t["top"]
        print(f"  {t['book']:<7} -> {t['top']:<8}（基督第 {t['christ_rank']} 名，边际 {t['margin']:.4f}）")

    christ_first = [t["book"] for t in traj if t["christ_rank"] == 1]
    print(f"\n  基督为 #1 的书卷: {christ_first if christ_first else '无'}")
    json.dump(report, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"saved -> {OUT}")


GV_VAL = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
          "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
          "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}

if __name__ == "__main__":
    main()
