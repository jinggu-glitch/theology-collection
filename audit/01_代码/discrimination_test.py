# -*- coding: utf-8 -*-
"""Significance test for the Torah-vs-control discrimination observed in the
mega corpus. Exact permutation test over book group assignments (C(8,5)=56),
plus pooled-aggregate analysis (all Torah pooled vs all control pooled).
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys
from itertools import combinations

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from valence_algebra import meet_valence
from analyze_center import cos_matrix
from mega_corpus_analysis import load_ezekiel
from book_stratification import parse_books, BOOKS

OUT = os.path.join(_BASE, "..", "02_数据", "discrimination_test.json")
CHRIST = {"耶稣", "弥赛亚", "基督因子"}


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
    labels = list(corpora.keys())
    TORAH = {"创世记", "出埃及记", "利未记", "民数记", "申命记"}

    # per-corpus Christ rank and Christ cosine
    ranks, coss = {}, {}
    for b, freq in corpora.items():
        Gs = np.array([gem(w) for w in freq])
        X = np.array([meet_valence(G, GV._factorize(G))[0] for G in Gs])
        w = np.array([freq[x] for x in freq], dtype=float)
        cen = (X * w[:, None]).sum(axis=0) / w.sum()
        sims = cos_matrix(cen.reshape(1, -1), E)[0]
        ranks[b] = int(np.where(np.argsort(-sims) == ci)[0][0]) + 1
        coss[b] = float(sims[ci])
    print("=== 各语料基督名次 ===")
    for b in labels:
        print(f"  {b:<8} rank={ranks[b]:<3} cos={coss[b]:.4f}  {'[托拉]' if b in TORAH else '[对照]'}")

    # exact permutation test on the rank difference
    obs_t = np.mean([ranks[b] for b in TORAH])
    obs_c = np.mean([ranks[b] for b in labels if b not in TORAH])
    obs_d = obs_c - obs_t
    others = [b for b in labels if b not in TORAH]
    null = []
    for combo in combinations(labels, 5):
        t = np.mean([ranks[b] for b in combo])
        c = np.mean([ranks[b] for b in labels if b not in combo])
        null.append(c - t)
    null = np.array(null)
    p_rank = float((null >= obs_d).sum() / len(null))
    print(f"\n=== 精确置换检验（名次差，C(8,5)=56 种分组）===")
    print(f"  观测: 托拉均名次 {obs_t:.1f} vs 对照 {obs_c:.1f}，差 {obs_d:.1f}")
    print(f"  零分布: mean {null.mean():.2f}, max {null.max():.2f}; p = {p_rank:.4f}")
    print(f"  判定: {'显著（托拉更基督中心）' if p_rank < 0.05 else '不显著'}")

    # same test on Christ COSINE (continuous, more power)
    obs_ct = np.mean([coss[b] for b in TORAH])
    obs_cc = np.mean([coss[b] for b in labels if b not in TORAH])
    obs_dc = obs_ct - obs_cc
    nullc = []
    for combo in combinations(labels, 5):
        t = np.mean([coss[b] for b in combo])
        c = np.mean([coss[b] for b in labels if b not in combo])
        nullc.append(t - c)
    nullc = np.array(nullc)
    p_cos = float((nullc >= obs_dc).sum() / len(nullc))
    print(f"\n=== 精确置换检验（基督余弦差）===")
    print(f"  观测: 托拉均 cos {obs_ct:.4f} vs 对照 {obs_cc:.4f}，差 {obs_dc:.4f}")
    print(f"  零分布: mean {nullc.mean():.4f}, max {nullc.max():.4f}; p = {p_cos:.4f}")
    print(f"  判定: {'显著' if p_cos < 0.05 else '不显著'}")

    # pooled aggregates (all Torah vs all control, token-weighted)
    print("\n=== 池化聚合（全部托拉 vs 全部对照，token 加权）===")
    for tag, bs in (("托拉五经", TORAH), ("对照组", set(labels) - TORAH)):
        agg = {}
        for b in bs:
            for w, c in corpora[b].items():
                agg[w] = agg.get(w, 0) + c
        Gs = np.array([gem(w) for w in agg])
        X = np.array([meet_valence(G, GV._factorize(G))[0] for G in Gs])
        w = np.array([agg[x] for x in agg], dtype=float)
        cen = (X * w[:, None]).sum(axis=0) / w.sum()
        sims = cos_matrix(cen.reshape(1, -1), E)[0]
        order = np.argsort(-sims)
        print(f"  {tag}: n={int(w.sum())} tokens | " +
              "  ".join(f"{names[i]}={sims[i]:.3f}" for i in order[:4]))
    out = {"ranks": ranks, "cos": coss,
           "perm_rank_p": p_rank, "perm_cos_p": p_cos,
           "torah_mean_rank": float(obs_t), "control_mean_rank": float(obs_c),
           "torah_mean_cos": float(obs_ct), "control_mean_cos": float(obs_cc)}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
