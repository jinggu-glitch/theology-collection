# -*- coding: utf-8 -*-
"""MEGA-CORPUS analysis: 底经.txt lexicon (Genesis-Judges) + ezekiel_words.csv
(the system's own word-level data for the whole book of Ezekiel, 18,731 words).

Purpose: (1) scale up 10x for statistical power; (2) add Ezekiel (a Prophets
book) as a CONTROL — if Christ centers only in the Torah books but not in
Ezekiel, the measurement discriminates; if it centers everywhere, it doesn't.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import csv
import json
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from valence_algebra import meet_valence
from analyze_center import cos_matrix

EZEK_WORDS = os.path.join(_BASE, "..", "..", "data", "ezekiel_words.csv")
LEX = os.path.join(_BASE, "..", "02_数据", "full_lexicon.json")
OUT = os.path.join(_BASE, "..", "02_数据", "mega_corpus_analysis.json")


def load_ezekiel():
    freq = Counter()
    chap_freq = {}
    with open(EZEK_WORDS, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            w = row["word"].strip()
            if not w:
                continue
            freq[w] += 1
            ch = int(row["hebrew_ch"])
            chap_freq.setdefault(ch, Counter())[w] += 1
    return freq, chap_freq


def valence_of(G):
    return meet_valence(G, GV._factorize(G))[0]


def gem(w):
    V = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
         "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
         "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}
    return sum(V.get(c, 0) for c in w)


def main():
    # entity targets
    names, E = [], []
    for name, heb, G in GV.ENTITIES:
        names.append(name); E.append(valence_of(G))
    E = np.array(E)

    ez_freq, ez_chap = load_ezekiel()
    print(f"以西结全书: {sum(ez_freq.values())} tokens, {len(ez_freq)} types, {len(ez_chap)} 章")

    def analyze(freq, label):
        Gs = np.array([gem(w) for w in freq])
        X = np.array([valence_of(G) for G in Gs])
        w = np.array([freq[x] for x in freq], dtype=float)
        cen = (X * w[:, None]).sum(axis=0) / w.sum()
        sims = cos_matrix(cen.reshape(1, -1), E)[0]
        order = np.argsort(-sims)
        ranks = {names[i]: r + 1 for r, i in enumerate(order)}
        margin = sims[order[0]] - sims[order[1]]
        return {"label": label, "n_tokens": int(w.sum()), "n_types": len(freq),
                "top": [(names[i], float(sims[i])) for i in order[:5]],
                "christ_rank": ranks["耶稣"], "christ_cos": float(sims[names.index("耶稣")]),
                "margin": float(margin), "christ_in_top3": ranks["耶稣"] <= 3}

    # Ezekiel whole + the 底经 books
    from book_stratification import parse_books, BOOKS
    per, _ = parse_books()
    corpora = []
    for b in BOOKS:
        if per[b]:
            corpora.append((per[b], b))
    corpora.append((ez_freq, "以西结(全卷)"))
    # Ezekiel first half / second half (structure check)
    half = len(ez_chap) // 2
    ez1, ez2 = Counter(), Counter()
    for ch, c in ez_chap.items():
        (ez1 if ch <= half else ez2).update(c)
    corpora.append((ez1, f"以西结 1-{half}章"))
    corpora.append((ez2, f"以西结 {half+1}-48章"))

    print(f"\n{'语料':<16}{'#1':<10}{'#2':<10}{'基督名次':<8}{'基督cos':<9}{'边际':<8}")
    results = []
    for freq, label in corpora:
        r = analyze(freq, label)
        results.append(r)
        print(f"{label:<16}{r['top'][0][0]:<10}{r['top'][1][0]:<10}{r['christ_rank']:<10}"
              f"{r['christ_cos']:<10.4f}{r['margin']:<10.4f}")

    # bootstrap determinacy at mega scale
    print("\n===  mega 规模可判定性（token 级自助 n=500）===")
    rng = np.random.default_rng(41)
    for freq, label in corpora:
        Gs = np.array([gem(w) for w in freq])
        X = np.array([valence_of(G) for G in Gs])
        w = np.array([freq[x] for x in freq], dtype=float)
        ms = []
        for _ in range(500):
            idx = rng.integers(0, len(X), len(X))
            wb, Xb = w[idx], X[idx]
            c = (Xb * wb[:, None]).sum(axis=0) / wb.sum()
            s = sorted(cos_matrix(c.reshape(1, -1), E)[0], reverse=True)
            ms.append(s[0] - s[1])
        ci_hi = float(np.percentile(ms, 97.5))
        r = next(x for x in results if x["label"] == label)
        det = r["margin"] > ci_hi
        r["ci95_hi"] = ci_hi; r["determinate"] = bool(det)
        print(f"  {label:<16} 边际 {r['margin']:.4f} vs CI95上界 {ci_hi:.4f} -> "
              f"{'DETERMINATE' if det else 'undetermined'}")

    # the discrimination test
    torah = [r for r in results if r["label"] in ("创世记", "出埃及记", "利未记", "民数记", "申命记")]
    ctrl = [r for r in results if r["label"] in ("约书亚记", "士师记", "以西结(全卷)")]
    tr = np.mean([r["christ_rank"] for r in torah])
    cr = np.mean([r["christ_rank"] for r in ctrl])
    print(f"\n=== 判别力检验 ===")
    print(f"  托拉五书平均基督名次: {tr:.1f}")
    print(f"  对照组（书/士/以西结）平均基督名次: {cr:.1f}")
    print(f"  判别: {'有（托拉显著更基督中心）' if tr < cr - 1 else '无显著判别'}")

    json.dump({"corpora": results, "torah_mean_rank": tr, "control_mean_rank": cr},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
