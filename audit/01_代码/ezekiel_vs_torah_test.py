# -*- coding: utf-8 -*-
"""Decisive single test: Ezekiel (n=18,731, system's own labels) vs pooled Torah
(n=9,416) on the 4+8-seat fraction. Two-proportion bootstrap + z-test.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import csv
import json
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from book_stratification import parse_books, BOOKS

OUT = os.path.join(_BASE, "..", "02_数据", "ezekiel_vs_torah_test.json")
TORAH = {"创世记", "出埃及记", "利未记", "民数记", "申命记"}
CHRIST_SEATS = {"Gate", "Resurrection"}  # CSV's own names: 4 = Gate, 8 = Resurrection


def gem(w):
    V = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
         "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
         "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}
    return sum(V.get(c, 0) for c in w)


def main():
    # Ezekiel: system's own labels
    ez_hits, ez_n = 0, 0
    with open(os.path.join(_BASE, "..", "..", "data", "ezekiel_words.csv"), encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ez_n += 1
            if row["seat"].strip() in CHRIST_SEATS:
                ez_hits += 1
    # Torah pool: derived from G via the system's own m14 rule
    per, _ = parse_books()
    t_hits, t_n = 0, 0
    for b in TORAH:
        for w, c in per[b].items():
            t_n += c
            if gem(w) % 14 in (4, 8):
                t_hits += c

    pt, pe = t_hits / t_n, ez_hits / ez_n
    print(f"=== 以西结 vs 托拉池（4号门位 + 8号复活位占比）===")
    print(f"  托拉池: {t_hits}/{t_n} = {pt:.4f}")
    print(f"  以西结: {ez_hits}/{ez_n} = {pe:.4f}")
    print(f"  差: {pt - pe:+.4f}（托拉是以西结的 {pt/pe:.2f} 倍）")

    # two-proportion z-test
    p_pool = (t_hits + ez_hits) / (t_n + ez_n)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / t_n + 1 / ez_n))
    z = (pt - pe) / se
    from scipy import stats as st
    p_z = float(2 * (1 - st.norm.cdf(abs(z))))
    print(f"\n  两比例 z 检验: z = {z:.3f}, p = {p_z:.2e}")
    print(f"  判定: {'显著' if p_z < 0.05 else '不显著'}")

    # bootstrap CI on the difference
    rng = np.random.default_rng(61)
    # token-level bootstrap: resample the pooled word lists
    torah_words = []
    for b in TORAH:
        for w, c in per[b].items():
            torah_words.extend([w] * min(c, 50))  # cap huge counts for memory
    ez_words = []
    with open(os.path.join(_BASE, "..", "..", "data", "ezekiel_words.csv"), encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ez_words.append(row["word"].strip())
    torah_words = np.array(torah_words); ez_words = np.array(ez_words)
    t_flag = np.array([gem(w) % 14 in (4, 8) for w in torah_words])
    diffs = []
    for _ in range(2000):
        it = rng.integers(0, len(torah_words), len(torah_words))
        ie = rng.integers(0, len(ez_words), len(ez_words))
        diffs.append(t_flag[it].mean() - (ez_hits / ez_n))  # Ezekiel fixed (full data)
    diffs = np.array(diffs)
    lo, hi = float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))
    print(f"  自助差异 CI95: [{lo:.4f}, {hi:.4f}]（托拉侧重采样）")

    # also per-Torah-book vs Ezekiel z-tests
    print(f"\n=== 各托拉书 vs 以西结（z 检验）===")
    for b in BOOKS:
        if b not in TORAH or not per[b]:
            continue
        h, n = 0, 0
        for w, c in per[b].items():
            n += c
            if gem(w) % 14 in (4, 8):
                h += c
        pb = h / n
        pp = (h + ez_hits) / (n + ez_n)
        seb = np.sqrt(pp * (1 - pp) * (1 / n + 1 / ez_n))
        zb = (pb - pe) / seb
        pzb = float(2 * (1 - st.norm.cdf(abs(zb))))
        print(f"  {b:<8} {pb:.4f} vs {pe:.4f}  z={zb:.2f}  p={pzb:.2e}  {'显著' if pzb < 0.05 else '不显著'}")

    json.dump({"torah_frac": pt, "ezekiel_frac": pe, "z": float(z), "p": p_z,
               "ratio": pt / pe}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
