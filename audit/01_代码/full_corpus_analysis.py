# -*- coding: utf-8 -*-
"""Full-corpus analysis: center & determinacy on the COMPLETE lexicon
(2,586 types / 12,910 tokens), vs the 516 curated exhibits.

Two centers:
  - type-level:    unweighted mean over unique words
  - token-level:   frequency-weighted mean (what the text actually SAYS most)
Both tested for alignment to declared targets + bootstrap determinacy.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from valence_algebra import meet_valence, determinacy_bootstrap, conflict_debt, layer_losses
from analyze_center import cos_matrix

LEX = os.path.join(_BASE, "..", "02_数据", "full_lexicon.json")
OUT = os.path.join(_BASE, "..", "02_数据", "full_corpus_analysis.json")


def load_lex():
    d = json.load(open(LEX, encoding="utf-8"))
    return d["types"], d["n_tokens"]


def valence_of(G):
    return meet_valence(G, GV._factorize(G))[0]


def main():
    types, n_tok = load_lex()
    Gs = np.array([t["G"] for t in types])
    freqs = np.array([t["freq"] for t in types], dtype=float)
    X = np.array([valence_of(G) for G in Gs])

    names, E = [], []
    for name, heb, G in GV.ENTITIES:
        names.append(name)
        E.append(valence_of(G))
    E = np.array(E)

    cen_type = X.mean(axis=0)
    cen_tok = (X * freqs[:, None]).sum(axis=0) / freqs.sum()

    def align(cen):
        return {nm: float(cos_matrix(cen.reshape(1, -1), E[i:i + 1])[0, 0])
                for i, nm in enumerate(names)}

    a_type, a_tok = align(cen_type), align(cen_tok)
    print(f"=== 全语料中心（{len(types)} 词型 / {n_tok} token）===")
    for tag, a in (("type-level", a_type), ("token-level", a_tok)):
        top = sorted(a.items(), key=lambda x: -x[1])[:6]
        print(f"\n  {tag}: " + "  ".join(f"{k}={v:.3f}" for k, v in top))
        christ = [(k, v) for k, v in top if k in ("耶稣", "弥赛亚", "基督因子")]
        print(f"    基督在前六: {christ if christ else '无'}")

    # determinacy (bootstrap over TOKENS, resampling the text itself)
    print("\n=== 全语料可判定性（token 级自助法，n=500）===")
    rng = np.random.default_rng(11)
    margins_t, margins_y = [], []
    for _ in range(500):
        idx = rng.integers(0, len(types), len(types))
        w = freqs[idx]
        Xb = X[idx]
        c = (Xb * w[:, None]).sum(axis=0) / w.sum()
        a = align(c)
        s = sorted(a.values(), reverse=True)
        margins_t.append(s[0] - s[1])
    m = np.array(margins_t)
    ci = [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
    top = sorted(a_tok.items(), key=lambda x: -x[1])
    margin = top[0][1] - top[1][1]
    print(f"  最高: {top[0][0]} ({top[0][1]:.4f})；次高: {top[1][0]} ({top[1][1]:.4f})；边际 {margin:.4f}")
    print(f"  自助边际 CI95: [{ci[0]:.4f}, {ci[1]:.4f}]")
    print(f"  判定: {'DETERMINATE' if margin > ci[1] else 'UNDETERMINED（边际未超抽样CI）'}")

    # attractor: pointing-map iteration on the token-weighted cloud
    print("\n=== 全语料吸引子（rk_recall_da 指向映射迭代）===")
    from paths import load_rk
    RK = load_rk()
    Pn = E / (np.linalg.norm(E, axis=1, keepdims=True) + 1e-12)
    # initial states sampled proportional to token frequency
    p = freqs / freqs.sum()
    inits = X[rng.choice(len(X), size=40, p=p)]
    finals = []
    for y0 in inits:
        def flow(t, y, tp=None):
            c = Pn @ (y / (np.linalg.norm(y) + 1e-12))
            return E[int(np.argmax(c))] - y
        res = RK.rk4_with_recall(flow, y0, 0.0, 30.0, 0.05, recall_period=10)
        finals.append(np.asarray(res.y_array)[-1])
    finals = np.array(finals)
    C = cos_matrix(finals, finals)
    labels = -np.ones(len(finals), dtype=int); lab = 0
    for i in range(len(finals)):
        if labels[i] >= 0:
            continue
        labels[i] = lab
        for j in range(i + 1, len(finals)):
            if labels[j] < 0 and C[i, j] > 0.99:
                labels[j] = lab
        lab += 1
    print(f"  吸引子数: {lab}")
    for l in range(lab):
        pts = finals[labels == l]
        cen = pts.mean(axis=0)
        near = names[int(np.argmax(Pn @ (cen / (np.linalg.norm(cen) + 1e-12))))]
        print(f"    簇{l}: n={len(pts):2d} -> {near}{' <== CHRIST' if near in ('耶稣','弥赛亚','基督因子') else ''}")

    # comparison with the 516-exhibit result
    print("\n=== 与 516 展品结果对比 ===")
    print(f"  516 展品质心: 真理 0.437 > 大卫 0.380 > 起初 0.354 > 雅巍 0.336 > 耶稣/弥赛亚 0.318 (第6)")
    print(f"  全语料 token 级: 见上")
    s516 = {"真理": .4372, "大卫": .3801, "耶稣": .3182}
    print(f"  耶稣在 516 展品中第 6；在全语料中第 {sorted(a_tok.values(), reverse=True).index(a_tok['耶稣'])+1}")

    out = {"n_types": len(types), "n_tokens": int(n_tok),
           "align_type": a_type, "align_token": a_tok,
           "bootstrap_ci95": ci, "margin_token": margin,
           "determinate": bool(margin > ci[1]),
           "n_attractors": lab}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"\nsaved -> {OUT}")


if __name__ == "__main__":
    main()
