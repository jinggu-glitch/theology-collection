# -*- coding: utf-8 -*-
"""Pooled-aggregate significance test: Torah pool vs control pool, Christ-cosine
difference with bootstrap CIs. Highest-power test available.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from valence_algebra import meet_valence
from analyze_center import cos_matrix
from mega_corpus_analysis import load_ezekiel
from book_stratification import parse_books, BOOKS

OUT = os.path.join(_BASE, "..", "02_数据", "pooled_significance.json")
TORAH = {"创世记", "出埃及记", "利未记", "民数记", "申命记"}


def gem(w):
    V = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
         "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
         "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}
    return sum(V.get(c, 0) for c in w)


def main():
    names, E = [], []
    for name, heb, G in GV.ENTITIES:
        names.append(name); E.append(meet_valence(G, GV._factorize(G))[0])
    E = np.array(E)
    ci = names.index("耶稣")

    per, _ = parse_books()
    ez_freq, _ = load_ezekiel()
    corpora = {b: per[b] for b in BOOKS if per[b]}
    corpora["以西结"] = ez_freq

    pools = {}
    for tag, bs in (("托拉", TORAH), ("对照", set(corpora) - TORAH)):
        agg = {}
        # sorted() keeps the aggregate order deterministic: a set of strings iterates
        # in hash-randomised order, which would otherwise make the seeded bootstrap
        # resample different rows on each run.
        for b in sorted(bs):
            for w, c in corpora[b].items():
                agg[w] = agg.get(w, 0) + c
        Gs = np.array([gem(w) for w in agg])
        X = np.array([meet_valence(G, GV._factorize(G))[0] for G in Gs])
        w = np.array([agg[x] for x in agg], dtype=float)
        pools[tag] = (X, w)

    rng = np.random.default_rng(51)
    print("=== 池化基督余弦 + 自助法 CI（n=1000）===")
    stats = {}
    for tag, (X, w) in pools.items():
        cen = (X * w[:, None]).sum(axis=0) / w.sum()
        point = float(cos_matrix(cen.reshape(1, -1), E[ci:ci + 1])[0, 0])
        bs = []
        for _ in range(1000):
            idx = rng.integers(0, len(X), len(X))
            wb, Xb = w[idx], X[idx]
            c = (Xb * wb[:, None]).sum(axis=0) / wb.sum()
            bs.append(float(cos_matrix(c.reshape(1, -1), E[ci:ci + 1])[0, 0]))
        bs = np.array(bs)
        lo, hi = float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
        stats[tag] = {"christ_cos": point, "ci95": [lo, hi], "n_tokens": int(w.sum())}
        print(f"  {tag}: cos(耶稣) = {point:.4f}  CI95 [{lo:.4f}, {hi:.4f}]  n={int(w.sum())}")

    d = stats["托拉"]["christ_cos"] - stats["对照"]["christ_cos"]
    # bootstrap the difference
    Xt, wt = pools["托拉"]; Xc, wc = pools["对照"]
    diffs = []
    for _ in range(1000):
        it = rng.integers(0, len(Xt), len(Xt)); ic = rng.integers(0, len(Xc), len(Xc))
        ct = (Xt[it] * wt[it][:, None]).sum(axis=0) / wt[it].sum()
        cc = (Xc[ic] * wc[ic][:, None]).sum(axis=0) / wc[ic].sum()
        diffs.append(float(cos_matrix(ct.reshape(1, -1), E[ci:ci + 1])[0, 0]) -
                     float(cos_matrix(cc.reshape(1, -1), E[ci:ci + 1])[0, 0]))
    diffs = np.array(diffs)
    lo, hi = float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))
    sig = lo > 0
    print(f"\n=== 差异检验 ===")
    print(f"  托拉 - 对照 = {d:.4f}  CI95 [{lo:.4f}, {hi:.4f}]")
    print(f"  判定: {'显著（托拉显著更基督中心）' if sig else '不显著（CI 跨 0）'}")

    # also: is Christ top-2 in Torah pool and NOT top-4 in control pool?
    print("\n=== 名次对比 ===")
    for tag, (X, w) in pools.items():
        cen = (X * w[:, None]).sum(axis=0) / w.sum()
        sims = cos_matrix(cen.reshape(1, -1), E)[0]
        order = np.argsort(-sims)
        print(f"  {tag}: " + "  ".join(f"{names[i]}({sims[i]:.3f})" for i in order[:6]))

    json.dump({"stats": stats, "diff": d, "diff_ci95": [lo, hi], "significant": bool(sig)},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
