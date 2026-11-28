# -*- coding: utf-8 -*-
"""Letter layer (体系自己的第一层：象形溯源) — 代数分辨率升级。

Letter glosses transcribed verbatim from The Base Scripture README's
pictograph table. Dual glosses (ג=Lifting up/Pride, ט=Hidden good/Judgment,
ז=Cut/Covenant, מ=Chaos/Nations/Spirit/Life) recorded as written.

Layer discipline (律2.1 + V4): the letter layer is a SEPARATE subspace,
not merged into the numeric layer. Full word valence = [numeric ; letter]
concatenation (each layer measured separately; translation loss per layer).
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

OUT = os.path.join(_BASE, "..", "02_数据", "letter_layer_run.json")

# ---------------- letter gloss table (Base Scripture README, verbatim) --------
LETTER_GLOSS = {
    "א": [("力量", +1.0), ("神", +1.0), ("我是", +0.5)],
    "ב": [("房屋", +0.5), ("家庭", +0.25)],
    "ג": [("升高", +0.5), ("骄傲", -0.5), ("运载", +0.25)],          # dual as written
    "ד": [("门", +1.0), ("通道", +0.5), ("谦卑", +0.25)],
    "ה": [("启示", +0.5), ("恩典", +0.5), ("气息", +0.25)],
    "ו": [("连接", +0.5), ("人", +0.25),("十架", +0.5)],
    "ז": [("切割", -0.5), ("约", +0.25)],                             # dual as written
    "ח": [("分别", +0.25), ("圣所", +0.5),("围墙", +0.25)],
    "ט": [("隐藏的善", +0.5), ("审判", -0.5), ("环绕", +0.25)],       # dual as written
    "י": [("手", +0.5), ("工作", +0.25), ("能力", +0.25)],
    "כ": [("遮盖", +0.5), ("赎罪", +0.5), ("祝福", +0.25)],
    "ל": [("教导", +0.5), ("权柄", +0.25)],
    "מ": [("水", +0.25), ("混沌", -0.5), ("众民", -0.25), ("生命", +0.5), ("灵", +0.25)],  # mixed as written
    "נ": [("降下的生命", +0.25), ("后裔", +0.25)],
    "ס": [("支撑", +0.5), ("荆棘", -0.25), ("保护", +0.25)],          # dual as written
    "ע": [("看见", +0.25), ("知识", +0.25)],
    "פ": [("言语", +0.25)],
    "צ": [("义", +0.5), ("欲望", -0.25)],
    "ק": [("窄门", +0.5), ("圣洁", +0.25)],
    "ר": [("为首", +0.5), ("基督", +0.5), ("起始", +0.25)],
    "ש": [("火", -0.5), ("吞吃", -0.5), ("神圣临在", +0.25)],        # dual as written
    "ת": [("十字", +1.0), ("约", +0.25), ("完成", +0.25)],
}
LETTER_DIMS = sorted({d for v in LETTER_GLOSS.values() for d, _ in v})
LIDX = {d: i for i, d in enumerate(LETTER_DIMS)}


def letter_vec(word):
    v = np.zeros(len(LETTER_DIMS))
    for c in word:
        for d, w in LETTER_GLOSS.get(c, []):
            v[LIDX[d]] += w
    return v


def full_vec(G, word):
    num = meet_valence(G, GV._factorize(G))[0]
    let = letter_vec(word)
    # L2-normalize each layer, then concatenate (equal declared weight)
    def norm(x):
        n = np.linalg.norm(x)
        return x / n if n > 0 else x
    return np.concatenate([norm(num), norm(let)])


def distinct_count(vectors):
    n = 0
    for i in range(len(vectors)):
        if all(not np.allclose(vectors[i], vectors[j], atol=1e-9) for j in range(i)):
            n += 1
    return n


def main():
    per, _ = parse_books()
    ents = [(nm, heb, G) for nm, heb, G in GV.ENTITIES]
    heb_words = {"耶稣": "ישוע", "弥赛亚": "משיח", "大卫": "דוד", "摩西": "משה",
                 "托拉": "תורה", "以色列": "ישראל", "雅巍": "יהוה", "真理": "אמת",
                 "天国": "מלכותשמים", "起初": "בראשית", "真耶利米": "ירמיה",
                 "新约": "ברית", "巴比伦": "בבל", "假基督": "שקר", "假耶利米": "ירמיהשקר",
                 "血海": "יםדם", "铁水": "ברזל", "永火": "אשעולם", "基督因子": "משיח",
                 "神Elohim": "אלהים", "假基督2": "אנטיכס"}

    # ---- entity distinctness under three configurations ----
    num_vecs = [meet_valence(G, GV._factorize(G))[0] for _, _, G in ents]
    let_vecs = [letter_vec(heb_words.get(nm, h)) for nm, h, _ in ents]
    full_vecs = [full_vec(G, heb_words.get(nm, h)) for nm, h, G in ents]
    print("=== 实体分辨率（三层配置）===")
    print(f"  数值层 only : {distinct_count(num_vecs)} / {len(ents)} 个不同的点")
    print(f"  字母层 only : {distinct_count(let_vecs)} / {len(ents)} 个不同的点")
    print(f"  合并空间    : {distinct_count(full_vecs)} / {len(ents)} 个不同的点")

    # pairwise distances in the combined space
    print("\n=== 合并空间中的关键距离（余弦）===")
    idx = {nm: i for i, (nm, _, _) in enumerate(ents)}
    def cosab(a, b):
        return float(cos_matrix(full_vecs[idx[a]].reshape(1, -1), full_vecs[idx[b]].reshape(1, -1))[0, 0])
    pairs = [("耶稣", "弥赛亚"), ("耶稣", "雅巍"), ("耶稣", "真理"), ("弥赛亚", "真理"),
             ("假基督", "巴比伦"), ("假基督", "假耶利米"), ("巴比伦", "假耶利米"),
             ("真耶利米", "新约"), ("耶稣", "大卫"), ("耶稣", "摩西"), ("耶稣", "托拉"),
             ("耶稣", "以色列"), ("耶稣", "天国")]
    for a, b in pairs:
        print(f"  cos({a:6s},{b:6s}) = {cosab(a,b):+.4f}")

    # ---- per-book centers under the combined space ----
    print("\n=== 各书卷中心（合并空间，token 级）===")
    F = np.array(full_vecs)
    names = [nm for nm, _, _ in ents]
    print(f"{'书卷':<8}{'#1':<12}{'#2':<12}{'基督名次':<8}{'边际':<8}")
    traj = {}
    for b in BOOKS:
        if not per[b]:
            continue
        rows, ws = [], []
        for w, c in per[b].items():
            G = sum(_V[ch] for ch in w)
            rows.append(full_vec(G, w)); ws.append(c)
        X = np.array(rows); w = np.array(ws, dtype=float)
        cen = (X * w[:, None]).sum(axis=0) / w.sum()
        sims = cos_matrix(cen.reshape(1, -1), F)[0]
        order = np.argsort(-sims)
        christ_rank = [names[i] for i in order].index("耶稣") + 1
        margin = sims[order[0]] - sims[order[1]]
        traj[b] = {"top": names[order[0]], "second": names[order[1]],
                   "christ_rank": christ_rank, "margin": float(margin)}
        print(f"{b:<8}{names[order[0]]:<12}{names[order[1]]:<12}{christ_rank:<10}{margin:<10.4f}")

    # bootstrap determinacy on the combined space
    print("\n=== 合并空间可判定性（token 级自助 n=300）===")
    rng = np.random.default_rng(31)
    for b in BOOKS:
        if not per[b]:
            continue
        rows, ws = [], []
        for w, c in per[b].items():
            G = sum(_V[ch] for ch in w)
            rows.append(full_vec(G, w)); ws.append(c)
        X = np.array(rows); w = np.array(ws, dtype=float)
        ms = []
        for _ in range(300):
            idx2 = rng.integers(0, len(X), len(X))
            wb, Xb = w[idx2], X[idx2]
            c = (Xb * wb[:, None]).sum(axis=0) / wb.sum()
            s = sorted(cos_matrix(c.reshape(1, -1), F)[0], reverse=True)
            ms.append(s[0] - s[1])
        ci_hi = float(np.percentile(ms, 97.5))
        m = traj[b]["margin"]
        print(f"  {b:<8} 边际 {m:.4f} vs CI95上界 {ci_hi:.4f} -> {'DETERMINATE' if m > ci_hi else 'undetermined'}")

    json.dump({"distinct": {"numeric": distinct_count(num_vecs), "letter": distinct_count(let_vecs),
                            "combined": distinct_count(full_vecs)},
               "trajectory": traj}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"saved -> {OUT}")


_V = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
      "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
      "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}

if __name__ == "__main__":
    main()
