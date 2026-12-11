# -*- coding: utf-8 -*-
"""价数代数 V — 实现（VALENCE_ALGEBRA_SPEC.md 可执行版）

修正记录：
  V4 用匹配粒度的标签条件熵（原精确因子集划分过细，L=0 是伪值）
  V5 冲突债改用归一化 gloss 子向量间的电视距（TV ∈ [0,1]，与对齐边际同量纲）
  V7 可判定性 = 自助法边际 CI + 系统性不确定度（族分歧 + 冲突债）
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from analyze_center import load_clean, cos_matrix


def _rk():
    """Lazy load of rk_recall_compensation: only the self-reference routines need it."""
    from paths import load_rk
    return load_rk()

OUT = os.path.join(_BASE, "..", "02_数据", "valence_algebra_run.json")
D = len(GV.DIMS)


# ---------------------------------------------------------------- V1: gloss DB
def build_gloss_db():
    db = {"seat": {}, "factor": {}, "entity": {}}
    for s, pairs in GV.SEATS.items():
        db["seat"][s] = {"context": "14位表(异象笔记)", "pairs": pairs}
    for f, pairs in GV.FACTORS.items():
        db["factor"][f] = {"context": "因子语义表", "pairs": pairs}
    for name, heb, G in GV.ENTITIES:
        db["entity"][name] = {"context": "簇表/展品", "G": G}
    return db


def vec_of(pairs):
    v = np.zeros(D)
    for d, w in pairs:
        v[GV.DIM_IDX[d]] += w
    return v


def norm_dist(v):
    s = np.abs(v).sum()
    return np.abs(v) / s if s > 0 else np.abs(v)


# ------------------------------------------------- V3: composition + envelope
# 规范合成 = 并集（sum）：匹配体系自己文档的实践——“33 = 3×11，含有三一与假光的因子”
# （并列记录，不是取小）。meet 与 product 作为精度包络的界（V9），不是替代真相。
# 第一次实现用 meet 导致座位层被吞掉（L(π_factor)=0）——那是规则违背语料实践的
# 可测量后果，已修正；meet 保留为 robustness 界。
def meet_valence(G, factors):
    seat = vec_of(GV.SEATS[G % 14])
    fvals = [vec_of(GV.FACTORS[f]) for f in factors if f in GV.FACTORS]
    if not fvals:
        return seat.copy(), seat.copy(), seat.copy(), 0.0
    # canonical: union (all glosses retained, conflicts visible as mixed valence)
    union = seat.copy()
    for v in fvals:
        union = union + v
    # envelope bounds
    fmeet = fvals[0].copy()
    for v in fvals[1:]:
        fmeet = np.minimum(fmeet, v)
    meet = np.minimum(seat, fmeet)
    prod = fvals[0].copy()
    for v in fvals[1:]:
        prod = prod * v
    prod = prod + seat
    env = float(np.mean(np.abs(np.vstack([meet, prod]) - union)))
    return union, meet, prod, env


# ------------------------------------------------- V4: matched-granularity losses
def layer_losses(recs):
    """V4: L(pi) = H(label_full | label_layer) / H(label_full),
    label = argmax gloss dimension. Both layers projected to the SAME label
    space (matched granularity), so the comparison is fair."""
    lf, ls, lfa = [], [], []
    for r in recs:
        meet, wsum, prod, _ = meet_valence(r["G"], r["factors"])
        seat = vec_of(GV.SEATS[r["G"] % 14])
        fvals = [vec_of(GV.FACTORS[f]) for f in r["factors"] if f in GV.FACTORS]
        fmeet = fvals[0].copy() if fvals else np.zeros(D)
        for v in fvals[1:]:
            fmeet = np.minimum(fmeet, v)
        lf.append(int(np.argmax(meet)))
        ls.append(int(np.argmax(seat)))
        lfa.append(int(np.argmax(fmeet)) if fvals else int(np.argmax(seat)))
    lf, ls, lfa = np.array(lf), np.array(ls), np.array(lfa)

    def H(x):
        p = np.bincount(x, minlength=D) / len(x)
        p = p[p > 0]
        return float(-(p * np.log2(p)).sum())

    def cond_H(x, y):
        n, tot = len(x), 0.0
        for v in np.unique(y):
            m = y == v
            if m.sum() == 0:
                continue
            tot += m.sum() / n * H(x[m])
        return tot

    Hf = H(lf)
    L_seat = cond_H(lf, ls) / Hf
    L_factor = cond_H(lf, lfa) / Hf
    return {"L_pi_seat": float(L_seat), "L_pi_factor": float(L_factor),
            "conflict_rule": "factor_overrides" if L_factor < L_seat else "seat_overrides",
            "margin": float(abs(L_seat - L_factor))}


# ------------------------------------------------- V5: TV-based conflict debt
DUAL_SEATS = {1, 3, 5, 8, 10, 13}
DUAL_FACTORS = {6, 19}

def entry_debt(pairs):
    """TV between the positive-gloss and negative-gloss sub-distributions."""
    pos = np.zeros(D); neg = np.zeros(D)
    for d, w in pairs:
        (pos if w > 0 else neg)[GV.DIM_IDX[d]] += abs(w)
    if pos.sum() == 0 or neg.sum() == 0:
        return 0.0
    p, q = norm_dist(pos), norm_dist(neg)
    return float(0.5 * np.abs(p - q).sum())

def conflict_debt(recs):
    seat_debts = {s: entry_debt(GV.SEATS[s]) for s in DUAL_SEATS}
    fac_debts = {f: entry_debt(GV.FACTORS[f]) for f in DUAL_FACTORS}
    per = []
    for r in recs:
        d = seat_debts.get(r["G"] % 14, 0.0)
        for f in set(r["factors"]):
            d += fac_debts.get(f, 0.0)
        per.append(d)
    return {"seat_dual_debts": {str(k): round(v, 4) for k, v in seat_debts.items()},
            "factor_dual_debts": {str(k): round(v, 4) for k, v in fac_debts.items()},
            "total_debt": float(sum(per)), "mean_debt": float(np.mean(per)),
            "note": "V5：TV 距 ∈[0,1]，与对齐边际同量纲；19 的债 = 最大冲突"}


# ------------------------------------------------- V6/V7: declared targets + determinacy
def alignments(recs):
    meets = np.array([meet_valence(r["G"], r["factors"])[0] for r in recs])
    cen = meets.mean(axis=0)
    out = {}
    for name, heb, G in GV.ENTITIES:
        tp = meet_valence(G, GV._factorize(G))[0]
        out[name] = float(cos_matrix(cen.reshape(1, -1), tp.reshape(1, -1))[0, 0])
    return out, cen, meets


def determinacy_bootstrap(recs, n_boot=500, seed=5):
    """V7: margin CI (bootstrap) + systematic budget (family disagreement + debt)."""
    rng = np.random.default_rng(seed)
    n = len(recs)
    ents = [(nm, G) for nm, _, G in GV.ENTITIES]
    margins = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        sub = [recs[i] for i in idx]
        meets = np.array([meet_valence(r["G"], r["factors"])[0] for r in sub])
        cen = meets.mean(axis=0)
        a = {}
        for nm, G in ents:
            tp = meet_valence(G, GV._factorize(G))[0]
            a[nm] = float(cos_matrix(cen.reshape(1, -1), tp.reshape(1, -1))[0, 0])
        s = sorted(a.items(), key=lambda x: -x[1])
        margins.append(s[0][1] - s[1][1])
    margins = np.array(margins)
    return {"margin_mean": float(margins.mean()),
            "margin_ci95": [float(np.percentile(margins, 2.5)), float(np.percentile(margins, 97.5))],
            "n_boot": n_boot}


# ------------------------------------------------- V8: self-referential fixed point
def pointing_map_iteration(recs):
    """V8: iterate the pointing map P(x) = profile of the entity closest to x.
    A 完全自指涉不动点 is x* with P(x*) = x*. 律3: if it exists it cannot be
    occupied — trajectories must ORBIT it (cycles), not settle. Measured with
    rk_recall_da on the flow dx/dt = P(x) - x, plus discrete iteration."""
    ents = [(nm, G) for nm, _, G in GV.ENTITIES]
    profiles = np.array([meet_valence(G, GV._factorize(G))[0] for _, G in ents])
    names = [nm for nm, _ in ents]
    Pn = profiles / (np.linalg.norm(profiles, axis=1, keepdims=True) + 1e-12)

    def P(x):
        c = Pn @ (x / (np.linalg.norm(x) + 1e-12))
        return profiles[int(np.argmax(c))]

    def flow(t, y):
        return P(y) - y

    rng = np.random.default_rng(3)
    lo, hi = profiles.min(axis=0), profiles.max(axis=0)
    inits = lo + rng.random((40, profiles.shape[1])) * (hi - lo)
    finals, cycles = [], []
    RK = _rk()
    for y0 in inits:
        res = RK.rk4_with_recall(flow, y0, 0.0, 30.0, 0.05, recall_period=10)
        finals.append(np.asarray(res.y_array)[-1])
        # discrete iteration to detect cycles (律3: orbit, not occupation)
        x, seen, cyc = y0.copy(), [], 0
        for _ in range(200):
            xn = P(x)
            for s in seen:
                if np.allclose(xn, s, atol=1e-6):
                    cyc = len(seen) - seen.index(s) if False else 1
                    break
            seen.append(xn); x = xn
            if np.allclose(x, y0, atol=1e-6) or (len(seen) > 1 and np.allclose(x, seen[-2], atol=1e-6)):
                break
        cycles.append(cyc if cyc else 0)
    finals = np.array(finals)
    # cluster final states (gap-based)
    from analyze_center import cos_matrix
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
    # for each cluster: self-reference test + residual drift
    out = []
    for l in range(lab):
        pts = finals[labels == l]
        cen = pts.mean(axis=0)
        pc = P(cen)
        selfref = float(cos_matrix(cen.reshape(1, -1), pc.reshape(1, -1))[0, 0])
        near = names[int(np.argmax(Pn @ (cen / (np.linalg.norm(cen) + 1e-12))))]
        drift = float(np.mean([RK.limit_cycle_distance(p, pts) for p in pts]))
        out.append({"cluster": l, "size": int(len(pts)), "nearest_entity": near,
                    "self_reference_cos": selfref, "orbit_drift": drift,
                    "is_christ": near in ("耶稣", "弥赛亚", "基督因子")})
    return {"n_attractors": lab, "clusters": out,
            "n_trajectories": len(finals),
            "note": "V8：不动点若存在只能被环绕（律3）；轨道漂移>0 即未被占据"}


def orbit_radius(target_G, recs):
    from analyze_center import valence_matrix
    X = valence_matrix(recs, "B")
    tp = valence_matrix([{"G": target_G, "factors": GV._factorize(target_G)}], "B")[0]
    def grad(t, y):
        d = tp - y
        r = np.linalg.norm(d)
        if r < 1e-9:
            return np.zeros_like(y)
        return d / r * min(r, 1.0)
    rng = np.random.default_rng(3)
    lo, hi = X.min(axis=0), X.max(axis=0)
    inits = lo + rng.random((20, X.shape[1])) * (hi - lo)
    finals = []
    RK = _rk()
    for y0 in inits:
        res = RK.rk4_with_recall(grad, y0, 0.0, 40.0, 0.05, recall_period=10)
        finals.append(np.asarray(res.y_array)[-1])
    finals = np.array(finals)
    radii = [float(np.linalg.norm(f - tp)) for f in finals]
    return {"target_G": target_G, "orbit_radius_mean": float(np.mean(radii)),
            "orbit_radius_std": float(np.std(radii)),
            "note": "V8：残余漂移=轨道半径；律3：不为0（受造限制）"}


# ------------------------------------------------- V9: family disagreement
def family(recs):
    """V9: canonical (union) vs its two bounds. Never averaged."""
    unions, meets, prods = [], [], []
    for r in recs:
        u, m, p, _ = meet_valence(r["G"], r["factors"])
        unions.append(u); meets.append(m); prods.append(p)
    U = np.array(unions)
    return {"canonical_vs_meet_bound": float(np.mean(np.abs(np.array(meets) - U))),
            "canonical_vs_product_bound": float(np.mean(np.abs(np.array(prods) - U))),
            "note": "V9：不可平均；分歧度即数据（结论对合成规则的敏感度）"}


def coverage():
    glossed = sum(1 for G in range(1, 2001)
                  if G % 14 in GV.SEATS and any(f in GV.FACTORS for f in GV._factorize(G)))
    return {"glossed_numbers_1_2000": glossed, "range": 2000,
            "coverage": glossed / 2000,
            "note": "律2：无 gloss 处输出'未判定'，不硬造"}


def main():
    recs = load_clean()
    db = build_gloss_db()
    report = {"n_exhibits": len(recs), "spec": "VALENCE_ALGEBRA_SPEC.md"}

    losses = layer_losses(recs)
    debt = conflict_debt(recs)
    report["V4_layer_losses"] = losses
    report["V5_conflict_debt"] = debt
    print("=== V4 层冲突裁决（匹配粒度条件熵）===")
    print(f"  L(π_seat)   = {losses['L_pi_seat']:.4f}")
    print(f"  L(π_factor) = {losses['L_pi_factor']:.4f}")
    print(f"  裁决：{losses['conflict_rule']}（边际 {losses['margin']:.4f}）——实测，非公设")
    print("\n=== V5 冲突债（语境索引，TV 距）===")
    print(f"  seat dual debts: {debt['seat_dual_debts']}")
    print(f"  factor dual debts: {debt['factor_dual_debts']}")
    print(f"  总债 {debt['total_debt']:.2f}；均值 {debt['mean_debt']:.4f}")

    align, cen, meets = alignments(recs)
    report["V6_alignments"] = align
    print("\n=== V6 各宣告目标对齐度 A(t)（不排序，只测量）===")
    for k, v in sorted(align.items(), key=lambda x: -x[1])[:10]:
        print(f"  A({k:8s}) = {v:.4f}")

    boot = determinacy_bootstrap(recs)
    fam = family(recs)
    sys_budget = fam["canonical_vs_meet_bound"] + debt["mean_debt"]
    s = sorted(align.items(), key=lambda x: -x[1])
    margin = s[0][1] - s[1][1]
    determinate = margin > boot["margin_ci95"][1] + sys_budget
    det = {"top": s[0], "second": s[1], "margin": margin,
           "bootstrap_margin_ci95": boot["margin_ci95"],
           "systematic_budget": sys_budget,
           "systematic_parts": {"canonical_vs_meet_bound": fam["canonical_vs_meet_bound"],
                                "conflict_debt_mean": debt["mean_debt"]},
           "determinate": bool(determinate),
           "verdict": "DETERMINATE" if determinate else "UNDETERMINED（边际未超 抽样CI+系统预算）"}
    report["V7_determinacy"] = det
    print("\n=== V7 可判定性检验 ===")
    print(f"  最高 A: {s[0][0]} ({s[0][1]:.4f})；次高: {s[1][0]} ({s[1][1]:.4f})；边际 {margin:.4f}")
    print(f"  自助边际 CI95: [{boot['margin_ci95'][0]:.4f}, {boot['margin_ci95'][1]:.4f}]")
    print(f"  系统预算: 合成界分歧 {fam['canonical_vs_meet_bound']:.4f} + 冲突债 {debt['mean_debt']:.4f} = {sys_budget:.4f}")
    print(f"  判定: {det['verdict']}")

    pmi = pointing_map_iteration(recs)
    report["V8_pointing_map"] = pmi
    print("\n=== V8 自指涉不动点检验（指向映射 P 的迭代；律3：只能环绕）===")
    print(f"  吸引子数: {pmi['n_attractors']}（40 条轨迹）")
    for c in pmi["clusters"]:
        print(f"  簇{c['cluster']}: n={c['size']:2d} 最近实体={c['nearest_entity']:6s} "
              f"自指cos={c['self_reference_cos']:.4f} 轨道漂移={c['orbit_drift']:.4f}"
              f"{' <== CHRIST' if c['is_christ'] else ''}")
    print(f"  唯一性: {'否（多吸引子）' if pmi['n_attractors'] > 1 else '是'}；"
          f"基督为中心: {'是' if any(c['is_christ'] for c in pmi['clusters']) else '否'}")

    report["V9_family"] = fam
    print("\n=== V9 族分歧（不可平均）===")
    print(f"  规范(并集) vs meet 界: {fam['canonical_vs_meet_bound']:.4f}；"
          f"vs product 界: {fam['canonical_vs_product_bound']:.4f}")

    cov = coverage()
    report["coverage"] = cov
    print("\n=== 覆盖（律2）===")
    print(f"  1..2000 有 gloss 的数: {cov['glossed_numbers_1_2000']}/2000 = {cov['coverage']:.1%}")

    json.dump(report, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"\nsaved -> {OUT}")


if __name__ == "__main__":
    main()
