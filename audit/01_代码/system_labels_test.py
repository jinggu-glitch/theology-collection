# -*- coding: utf-8 -*-
"""The system's OWN labels test: for each corpus, the fraction of words the
system itself assigns to Christ-associated seats/clusters:
  seat 4 (门位, "弥赛亚本大卫424在此"), seat 8 (复活位, 耶稣386/弥赛亚358),
  Double Four cluster, Double Five cluster.
This uses the system's own classification (its own seat/cluster columns),
not our algebra — the most direct evidence available. Torah vs control.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import csv
import json
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mega_corpus_analysis import load_ezekiel
from book_stratification import parse_books, BOOKS

OUT = os.path.join(_BASE, "..", "02_数据", "system_labels_test.json")
TORAH = {"创世记", "出埃及记", "利未记", "民数记", "申命记"}

CHRIST_SEATS = {"Door", "Resurrection"}
CHRIST_CLUSTERS = {"Double Four", "Double Five"}


def load_ezekiel_labels():
    seats, clusters = Counter(), Counter()
    n = 0
    with open(os.path.join(_BASE, "..", "..", "data", "ezekiel_words.csv"), encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            n += 1
            seats[row["seat"].strip()] += 1
            cl = row["cluster"].strip()
            if cl:
                clusters[cl.split("·")[0].strip()] += 1
    return seats, clusters, n


def gem(w):
    V = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
         "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
         "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}
    return sum(V.get(c, 0) for c in w)


SEAT_EN = {0: "Zero", 1: "One", 2: "Joseph", 3: "One-step", 4: "Door", 5: "I/Void",
           6: "Man/Babel", 7: "Truth", 8: "Resurrection", 9: "Suffering", 10: "Costume",
           11: "False Light", 12: "Liar", 13: "Love/Reject"}


def main():
    # Ezekiel: system's own labels
    ez_seats, ez_clusters, ez_n = load_ezekiel_labels()
    ez_christ_seat = sum(ez_seats[s] for s in CHRIST_SEATS) / ez_n
    ez_christ_cl = sum(v for k, v in ez_clusters.items() if k in CHRIST_CLUSTERS) / ez_n
    print(f"=== 以西结（体系自己的标签，n={ez_n} 词）===")
    print(f"  4号门位+8号复活位 占比: {ez_christ_seat:.4f}")
    print(f"  双四+双五 簇占比:      {ez_christ_cl:.4f}")
    print(f"  座位分布 top: {ez_seats.most_common(6)}")

    # 底经 books: derive seats from G (the system's own m14 rule)
    per, _ = parse_books()
    print(f"\n=== 底经各书（体系自己的 m14 规则派生）===")
    rows = {}
    for b in BOOKS:
        if not per[b]:
            continue
        n = sum(per[b].values())
        c4 = c8 = 0
        for w, c in per[b].items():
            s = gem(w) % 14
            if s == 4:
                c4 += c
            elif s == 8:
                c8 += c
        frac = (c4 + c8) / n
        rows[b] = frac
        tag = "[托拉]" if b in TORAH else "[对照]"
        print(f"  {b:<8} 4+8号位占比 {frac:.4f}  {tag}")
    rows["以西结"] = ez_christ_seat
    print(f"  {'以西结':<8} 4+8号位占比 {ez_christ_seat:.4f}  [对照]")

    # significance: exact permutation on the 8 book fractions
    from itertools import combinations
    labels = list(rows.keys())
    obs_t = np.mean([rows[b] for b in TORAH])
    obs_c = np.mean([rows[b] for b in labels if b not in TORAH])
    obs_d = obs_t - obs_c
    null = []
    for combo in combinations(labels, 5):
        t = np.mean([rows[b] for b in combo])
        c = np.mean([rows[b] for b in labels if b not in combo])
        null.append(t - c)
    null = np.array(null)
    p = float((null >= obs_d).sum() / len(null))
    print(f"\n=== 精确置换检验（4+8号位占比，托拉 vs 对照）===")
    print(f"  托拉均值 {obs_t:.4f} vs 对照 {obs_c:.4f}，差 {obs_d:.4f}")
    print(f"  零分布 max {null.max():.4f}; p = {p:.4f}")
    print(f"  判定: {'显著' if p < 0.05 else '不显著'}")

    # Ezekiel vs each Torah book (Ezekiel n=18731 is the largest single corpus)
    print(f"\n=== 以西结 vs 各托拉书（4+8号位占比）===")
    for b in TORAH:
        print(f"  {b:<8} {rows[b]:.4f} vs 以西结 {ez_christ_seat:.4f}  差 {rows[b]-ez_christ_seat:+.4f}")

    json.dump({"fractions": rows, "perm_p": p, "obs_diff": float(obs_d),
               "ezekiel_n": ez_n}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
