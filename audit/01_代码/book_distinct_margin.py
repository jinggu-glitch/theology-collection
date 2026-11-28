# -*- coding: utf-8 -*-
"""Distinct-profile margin per book: deduplicate entity profiles (Jesus and
Messiah occupy the SAME point in gloss space: both seat 8 + factor 2), then
compute the margin between the top distinct profile and the next.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from valence_algebra import meet_valence
from analyze_center import cos_matrix
from book_stratification import parse_books, BOOKS

OUT = os.path.join(_BASE, "..", "02_数据", "book_stratification_distinct.json")


def main():
    per, _ = parse_books()
    names, E = [], []
    for name, heb, G in GV.ENTITIES:
        names.append(name); E.append(meet_valence(G, GV._factorize(G))[0])
    E = np.array(E)

    # deduplicate profiles
    groups = []  # list of (members, vector)
    for i, nm in enumerate(names):
        for g in groups:
            if np.allclose(g[1], E[i], atol=1e-9):
                g[0].append(nm); break
        else:
            groups.append(([nm], E[i]))
    print(f"实体 profile 去重: {len(names)} 个名字 -> {len(groups)} 个不同的点")
    for members, v in groups:
        if len(members) > 1:
            print(f"  同点: {members}")

    print(f"\n{'书卷':<8}{'#1(去重)':<14}{'#2(去重)':<14}{'边际':<10}{'判定':<12}")
    out = {}
    rng = np.random.default_rng(21)
    for b in BOOKS:
        if not per[b]:
            continue
        Gs = np.array([sum(GV.__dict__ and 0 or _VAL[c] for c in w) for w in per[b]])
        X = np.array([meet_valence(G, GV._factorize(G))[0] for G in Gs])
        w = np.array([per[b][w] for w in per[b]], dtype=float)
        cen = (X * w[:, None]).sum(axis=0) / w.sum()
        sims = [float(cos_matrix(cen.reshape(1, -1), g[1].reshape(1, -1))[0, 0]) for g in groups]
        order = np.argsort(-np.array(sims))
        top, second = order[0], order[1]
        margin = sims[top] - sims[second]
        # bootstrap on distinct profiles
        ms = []
        for _ in range(300):
            idx = rng.integers(0, len(X), len(X))
            wb, Xb = w[idx], X[idx]
            c = (Xb * wb[:, None]).sum(axis=0) / wb.sum()
            s = [float(cos_matrix(c.reshape(1, -1), g[1].reshape(1, -1))[0, 0]) for g in groups]
            s = sorted(s, reverse=True)
            ms.append(s[0] - s[1])
        ci_hi = float(np.percentile(ms, 97.5))
        det = margin > ci_hi
        n1 = "+".join(groups[top][0]); n2 = "+".join(groups[second][0])
        print(f"{b:<8}{n1:<14}{n2:<14}{margin:<12.4f}{'DETERMINATE' if det else 'undetermined':<12}")
        out[b] = {"top": n1, "second": n2, "margin": margin, "ci95_hi": ci_hi,
                  "determinate": bool(det), "n_tokens": int(w.sum())}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"saved -> {OUT}")


_VAL = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
        "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
        "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}

if __name__ == "__main__":
    main()
