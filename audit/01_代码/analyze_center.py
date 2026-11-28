# -*- coding: utf-8 -*-
"""Vectorized center analysis (numpy). Same pre-registered criteria as
PREREGISTRATION.md, fast enough for the 1000-run permutation test.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV

DATA = os.path.join(_BASE, "..", "02_数据", "dijing_extract.json")
OUT = os.path.join(_BASE, "..", "02_数据", "center_analysis.json")
CHRIST = {"耶稣", "弥赛亚", "基督因子"}
VARIANTS = ["A", "B", "C"]
D = len(GV.DIMS)
DIM_IDX = GV.DIM_IDX


def seat_matrix():
    M = np.zeros((14, D))
    for s, pairs in GV.SEATS.items():
        for d, w in pairs:
            M[s, DIM_IDX[d]] += w
    return M


def factor_matrix():
    fs = sorted(GV.FACTORS)
    M = np.zeros((len(fs), D))
    for i, f in enumerate(fs):
        for d, w in GV.FACTORS[f]:
            M[i, DIM_IDX[d]] += w
    return fs, M


def load_clean():
    recs = json.load(open(DATA, encoding="utf-8"))
    clean = [r for r in recs if "stated" not in r]
    seen, out = set(), []
    for r in clean:
        if r["G"] < 2 or r["key"] in seen:
            continue
        seen.add(r["key"])
        out.append(r)
    return out


def valence_matrix(recs, variant):
    """NxD valence matrix for all exhibits under a variant."""
    SM = seat_matrix()
    fs, FM = factor_matrix()
    fidx = {f: i for i, f in enumerate(fs)}
    logw = np.array([np.log2(f) for f in fs])
    N = len(recs)
    X = np.zeros((N, D))
    for i, r in enumerate(recs):
        G, facs = r["G"], r["factors"]
        seat = SM[G % 14].copy()
        frows = [(fidx[f], f) for f in facs if f in fidx]
        if variant == "A":
            v = seat.copy()
            for fi, f in frows:
                v = np.minimum(v, FM[fi])
            X[i] = v
        elif variant == "B":
            v = seat.copy()
            for fi, f in frows:
                v = v + logw[fi] * FM[fi]
            X[i] = v
        elif variant == "C":
            if frows:
                v = FM[frows[0][0]].copy()
                for fi, f in frows[1:]:
                    v = v * FM[fi]
                v = v + seat
            else:
                v = seat
            X[i] = v
    return X


def entity_matrix(variant):
    SM = seat_matrix()
    fs, FM = factor_matrix()
    fidx = {f: i for i, f in enumerate(fs)}
    logw = np.array([np.log2(f) for f in fs])
    names, rows = [], []
    for name, heb, G in GV.ENTITIES:
        facs = GV._factorize(G)
        seat = SM[G % 14].copy()
        frows = [(fidx[f], f) for f in facs if f in fidx]
        if variant == "A":
            v = seat.copy()
            for fi, f in frows:
                v = np.minimum(v, FM[fi])
        elif variant == "B":
            v = seat.copy()
            for fi, f in frows:
                v = v + logw[fi] * FM[fi]
        elif variant == "C":
            if frows:
                v = FM[frows[0][0]].copy()
                for fi, f in frows[1:]:
                    v = v * FM[fi]
                v = v + seat
            else:
                v = seat
        names.append(name)
        rows.append(v)
    return names, np.array(rows)


def cos_matrix(A, B):
    An = A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-12)
    Bn = B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-12)
    return An @ Bn.T


def nearest(vec, names, E, topk=4):
    sims = cos_matrix(vec.reshape(1, -1), E)[0]
    order = np.argsort(-sims)[:topk]
    return [(float(sims[i]), names[i]) for i in order]


def permute_vocab(rng):
    """Randomly reassign gloss vectors among seats and among factors."""
    import copy
    seats_bak = copy.deepcopy(GV.SEATS); fac_bak = copy.deepcopy(GV.FACTORS)
    sk = list(GV.SEATS); sh = sk[:]; rng.shuffle(sh)
    GV.SEATS.clear()
    for o, n in zip(sk, sh):
        GV.SEATS[n] = seats_bak[o]
    fk = list(GV.FACTORS); fh = fk[:]; rng.shuffle(fh)
    GV.FACTORS.clear()
    for o, n in zip(fk, fh):
        GV.FACTORS[n] = fac_bak[o]


def restore_vocab(seats_bak, fac_bak):
    GV.SEATS.clear(); GV.SEATS.update(seats_bak)
    GV.FACTORS.clear(); GV.FACTORS.update(fac_bak)


def hostile_vocab():
    import copy
    seats_bak = copy.deepcopy(GV.SEATS); fac_bak = copy.deepcopy(GV.FACTORS)
    for k in GV.SEATS:
        GV.SEATS[k] = [(d, -w if w < 0 else w * 0.3) for d, w in GV.SEATS[k]]
    for k in GV.FACTORS:
        GV.FACTORS[k] = [(d, -w if w < 0 else w * 0.3) for d, w in GV.FACTORS[k]]
    return seats_bak, fac_bak


def main():
    import random
    recs = load_clean()
    print(f"clean exhibits: {len(recs)}")
    report = {"n_clean": len(recs), "variants": {}}

    for var in VARIANTS:
        X = valence_matrix(recs, var)
        names, E = entity_matrix(var)
        cen = X.mean(axis=0)
        # medoid via mean cosine
        C = cos_matrix(X, X)
        med = X[int(np.argmax(C.mean(axis=1)))]
        hi = X[X.sum(axis=1) > 0]
        cen_hi = hi.mean(axis=0) if len(hi) else cen
        res = {"centroid": nearest(cen, names, E), "medoid": nearest(med, names, E),
               "high_valence_centroid": nearest(cen_hi, names, E),
               "n_exhibits": len(X), "n_high_valence": len(hi)}
        report["variants"][var] = res
        print(f"\n=== variant {var} ===")
        for k in ("centroid", "medoid", "high_valence_centroid"):
            t = res[k]
            flag = " <== CHRIST" if t[0][1] in CHRIST else ""
            print(f"  {k:22s} -> {t[0][1]} (cos={t[0][0]:.4f}) | 2nd {t[1][1]} ({t[1][0]:.4f}){flag}")

    # C4 permutation test (variant B, centroid)
    import copy
    seats_bak = copy.deepcopy(GV.SEATS); fac_bak = copy.deepcopy(GV.FACTORS)
    rng = random.Random(20261128)
    counts = {}
    n_perm = 1000
    for _ in range(n_perm):
        permute_vocab(rng)
        X = valence_matrix(recs, "B")
        names, E = entity_matrix("B")
        cen = X.mean(axis=0)
        name = nearest(cen, names, E, 1)[0][1]
        counts[name] = counts.get(name, 0) + 1
    restore_vocab(seats_bak, fac_bak)
    real = report["variants"]["B"]["centroid"][0][1]
    christ_hits = sum(v for k, v in counts.items() if k in CHRIST)
    report["permutation"] = {"real_center": real, "n_perm": n_perm,
                             "christ_center_rate": christ_hits / n_perm,
                             "top": sorted(counts.items(), key=lambda x: -x[1])[:8]}
    print(f"\n=== C4 permutation (n={n_perm}, variant B centroid) ===")
    print(f"  real center: {real}; christ-center rate under shuffling: {christ_hits/n_perm:.3f}")
    print(f"  null top: {sorted(counts.items(), key=lambda x: -x[1])[:8]}")

    # C5 hostile encoding
    sb, fb = hostile_vocab()
    X = valence_matrix(recs, "B")
    names, E = entity_matrix("B")
    cen = X.mean(axis=0)
    C = cos_matrix(X, X)
    med = X[int(np.argmax(C.mean(axis=1)))]
    hi = X[X.sum(axis=1) > 0]
    cen_hi = hi.mean(axis=0) if len(hi) else cen
    res = {"centroid": nearest(cen, names, E), "medoid": nearest(med, names, E),
           "high_valence_centroid": nearest(cen_hi, names, E)}
    report["hostile"] = res
    print("\n=== C5 hostile encoding (dual glosses inverted, variant B) ===")
    for k in ("centroid", "medoid", "high_valence_centroid"):
        t = res[k]
        print(f"  {k:22s} -> {t[0][1]} (cos={t[0][0]:.4f}) | 2nd {t[1][1]} ({t[1][0]:.4f})")
    restore_vocab(sb, fb)

    # verdict
    verdict = {}
    for var in VARIANTS:
        v = report["variants"][var]
        tops = [v["centroid"][0], v["medoid"][0], v["high_valence_centroid"][0]]
        christ = sum(1 for t in tops if t[1] in CHRIST)
        margin = v["centroid"][0][0] - v["centroid"][1][0]
        verdict[var] = {"christ_centers": christ, "centroid_margin": margin,
                        "pass": christ == 3 and margin > 0.05}
    report["verdict"] = verdict
    print("\n=== verdict vs pre-registered criteria ===")
    for var in VARIANTS:
        v = verdict[var]
        print(f"  variant {var}: christ centers {v['christ_centers']}/3, margin {v['centroid_margin']:.4f} -> {'PASS' if v['pass'] else 'FAIL'}")
    perm = report["permutation"]
    print(f"  C4 permutation: christ-center rate {perm['christ_center_rate']:.3f} (real center {perm['real_center']})")
    h = report["hostile"]["centroid"][0][1]
    print(f"  C5 hostile encoding: centroid -> {h}")

    json.dump(report, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"\nsaved -> {OUT}")


if __name__ == "__main__":
    main()
