# -*- coding: utf-8 -*-
"""Dynamical analysis with rk_recall_da: does the 底经 gloss field have a
unique complete self-referential fixed point, and which entity is it?

Design (pre-registered in PREREGISTRATION.md):
  Field V(x) = sum_i K(x, x_i) * s_i   (Gaussian kernel over the exhibit cloud,
                                         s_i = signed total valence of exhibit i)
  Flow 1 (attraction):  dx/dt = +grad V
  Flow 2 (repulsor, per 律3 不可占据): dx/dt = +grad V + kappa*(x-c)/|x-c|^3
  Integration: rk4_with_recall (recall_period=10) from 40 initial conditions.
  Measurements:
    - attractor uniqueness: cluster count of pooled omega-limit points
    - P* (max-entropy anchor on the limit set, library's own definition)
    - nearest standard entity to P*
    - residual drift (律3: drift -> 0 but never 0; measure the floor)
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys

import numpy as np

from paths import load_rk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RK = load_rk()
import gloss_vocab as GV
from analyze_center import valence_matrix, entity_matrix, load_clean, cos_matrix

CHRIST = {"耶稣", "弥赛亚", "基督因子"}
OUT = os.path.join(_BASE, "..", "02_数据", "dynamics_analysis.json")


def build_field(X, s):
    """Gaussian-kernel valence field. Returns V and grad V."""
    # bandwidth: median heuristic
    idx = np.random.default_rng(0).choice(len(X), size=min(300, len(X)), replace=False)
    D2 = np.linalg.norm(X[idx][:, None] - X[idx][None], axis=2)
    bw = float(np.median(D2[D2 > 0])) + 1e-9

    def V(x):
        d2 = np.sum((X - x) ** 2, axis=1)
        w = np.exp(-d2 / (2 * bw ** 2))
        return float(np.sum(w * s))

    def gradV(x):
        d = X - x
        d2 = np.sum(d ** 2, axis=1)
        w = np.exp(-d2 / (2 * bw ** 2)) * s
        return np.sum(w[:, None] * d, axis=0) / (bw ** 2)

    return V, gradV, bw


def integrate(grad, y0, t_end=60.0, h=0.05, repulse=None):
    def f(t, y):
        g = grad(y)
        if repulse is not None:
            c, k = repulse
            r = np.linalg.norm(y - c)
            if r > 1e-9:
                g = g + k * (y - c) / (r ** 3 + 1e-9)
        return g
    res = RK.rk4_with_recall(f, y0, 0.0, t_end, h, recall_period=10)
    return res


def cluster_count(P, thresh=None):
    """Simple single-linkage-ish clustering by gap statistic on pairwise dists."""
    if len(P) < 2:
        return 1, P
    Dm = np.linalg.norm(P[:, None] - P[None], axis=2)
    off = Dm[np.triu_indices(len(P), 1)]
    if thresh is None:
        thresh = float(np.percentile(off, 25)) * 1.5 + 1e-12
    # greedy clustering
    labels = -np.ones(len(P), dtype=int)
    lab = 0
    for i in range(len(P)):
        if labels[i] >= 0:
            continue
        labels[i] = lab
        for j in range(i + 1, len(P)):
            if labels[j] < 0 and Dm[i, j] < thresh:
                labels[j] = lab
        lab += 1
    return lab, labels


def main():
    recs = load_clean()
    report = {"flows": {}}
    variant = "B"
    X = valence_matrix(recs, variant)
    names, E = entity_matrix(variant)
    s = X.sum(axis=1)
    V, gradV, bw = build_field(X, s)
    print(f"exhibits: {len(X)}, dims: {X.shape[1]}, kernel bw: {bw:.3f}")

    rng = np.random.default_rng(7)
    lo, hi = X.min(axis=0), X.max(axis=0)
    inits = lo + rng.random((40, X.shape[1])) * (hi - lo)

    for mode in ("attraction", "repulsor"):
        trajs = []
        for y0 in inits:
            if mode == "attraction":
                res = integrate(gradV, y0)
            else:
                # repulsor around the field's own max estimate
                c = X[np.argmax(s)]
                res = integrate(gradV, y0, repulse=(c, 0.5))
            y = res.y_array if hasattr(res, "y_array") else res
            trajs.append(np.asarray(y)[-1])
        trajs = np.array(trajs)
        tail = trajs  # final states = omega-limit samples (drift->0 regime)
        k, labels = cluster_count(tail)
        p_star = RK.locate_p_star(tail)
        sims = cos_matrix(p_star.reshape(1, -1), E)[0]
        order = np.argsort(-sims)[:5]
        near = [(float(sims[i]), names[i]) for i in order]
        # residual drift of each trajectory end to the pooled limit set
        drifts = [RK.limit_cycle_distance(t, tail) for t in trajs]
        # between-cluster vs within-cluster spread
        spreads = []
        for l in range(k):
            pts = tail[labels == l]
            if len(pts) > 1:
                spreads.append(float(np.mean(np.linalg.norm(pts - pts.mean(axis=0), axis=1))))
        report["flows"][mode] = {
            "n_attractor_clusters": k,
            "p_star_nearest": near,
            "residual_drift_mean": float(np.mean(drifts)),
            "residual_drift_max": float(np.max(drifts)),
            "within_spread": spreads,
            "christ_is_center": near[0][1] in CHRIST,
        }
        print(f"\n=== flow: {mode} ===")
        print(f"  attractor clusters: {k}")
        print(f"  P* (max-entropy anchor) nearest: {near[0][1]} (cos={near[0][0]:.4f}) | 2nd {near[1][1]} ({near[1][0]:.4f})")
        print(f"  residual drift mean/max: {np.mean(drifts):.6f} / {np.max(drifts):.6f}")
        print(f"  within-cluster spread: {[f'{v:.4f}' for v in spreads]}")

    # Christ-axis test: is the attractor's projection onto the Christ entity stable?
    print("\n=== self-reference test (完全自指涉) ===")
    for mode in ("attraction", "repulsor"):
        r = report["flows"][mode]
        # a fixed point x* is "self-referential" if pointing-map(x*) ~ x*:
        # approximate by checking whether P*'s gloss vector points back to itself
        v = r["p_star_nearest"][0][1]
        print(f"  {mode}: P* -> {v}; self-referential (P* points to itself): "
              f"{'YES' if v in ('耶稣','弥赛亚','基督因子') else 'NO'}")

    json.dump(report, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"\nsaved -> {OUT}")


if __name__ == "__main__":
    main()
