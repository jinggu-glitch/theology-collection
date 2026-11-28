# -*- coding: utf-8 -*-
"""NN fitting of the 底经 gloss distribution + visualization.

Task: learn the pointing map  features(G) -> valence vector  with a small MLP,
then ask the trained model:
  1. What is the center of the predicted field over the number line (G=1..2000)?
  2. Which standard entity is nearest to that center?
  3. Specifically: what does 611 (Torah) and its neighborhood point to?
  4. Latent-space center of the exhibits.
Visualization: PCA scatter of exhibits + entity vectors + predicted field.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from analyze_center import valence_matrix, entity_matrix, load_clean, cos_matrix

OUT = os.path.join(_BASE, "..", "02_数据", "nn_analysis.json")
FIG = os.path.join(_BASE, "..", "04_图表", "nn_visualization.png")
CHRIST = {"耶稣", "弥赛亚", "基督因子"}


def feats(G, facs):
    f = [G / 1000.0, (G % 14) / 14.0, (G % 7) / 7.0,
         (sum(int(c) for c in str(G)) if G < 10 else sum(int(c) for c in str(G))) / 45.0,
         1.0 if (G > 1 and all(G % d for d in range(2, int(G ** 0.5) + 1))) else 0.0,
         np.log2(len(facs) + 1) / 4.0,
         (max(facs) if facs else 0) / 500.0,
         (min(facs) if facs else 0) / 50.0,
         np.log2(G + 1) / 12.0,
         (G % 42) / 42.0, (G % 49) / 49.0]
    return f


class MLP(nn.Module):
    def __init__(self, d_in, d_out, d_hid=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_in, d_hid), nn.ReLU(),
            nn.Linear(d_hid, d_hid), nn.ReLU(),
            nn.Linear(d_hid, d_out))

    def forward(self, x):
        return self.net(x)


def main():
    torch.manual_seed(0)
    np.random.seed(0)
    recs = load_clean()
    variant = "B"
    X = valence_matrix(recs, variant)
    names, E = entity_matrix(variant)
    F = np.array([feats(r["G"], r["factors"]) for r in recs], dtype=np.float32)

    Xt = torch.tensor(X, dtype=torch.float32)
    Ft = torch.tensor(F, dtype=torch.float32)
    model = MLP(F.shape[1], X.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    n = len(F)
    for ep in range(3000):
        opt.zero_grad()
        pred = model(Ft)
        loss = ((pred - Xt) ** 2).mean()
        loss.backward()
        opt.step()
        if ep % 1000 == 0:
            print(f"  epoch {ep}: mse {loss.item():.5f}")
    with torch.no_grad():
        pred = model(Ft).numpy()
    ss_res = np.sum((pred - X) ** 2)
    ss_tot = np.sum((X - X.mean(axis=0)) ** 2)
    r2 = 1 - ss_res / ss_tot
    print(f"  final train R2 = {r2:.4f} (n={n})")

    # ---- predicted field over the number line ----
    with torch.no_grad():
        Gs = np.arange(1, 2001)
        Fg = np.array([feats(g, GV._factorize(g)) for g in Gs], dtype=np.float32)
        field = model(torch.tensor(Fg)).numpy()
    field_center = field.mean(axis=0)
    sims = cos_matrix(field_center.reshape(1, -1), E)[0]
    order = np.argsort(-sims)[:5]
    field_near = [(float(sims[i]), names[i]) for i in order]
    print("\n=== NN predicted field center (G=1..2000) ===")
    print(f"  nearest entities: {field_near}")

    # ---- Torah (611) and neighborhood ----
    with torch.no_grad():
        F611 = np.array([feats(611, GV._factorize(611))], dtype=np.float32)
        v611 = model(torch.tensor(F611)).numpy()[0]
    s611 = cos_matrix(v611.reshape(1, -1), E)[0]
    o611 = np.argsort(-s611)[:5]
    near611 = [(float(s611[i]), names[i]) for i in o611]
    print("\n=== what the NN says 611 (Torah) points to ===")
    print(f"  {near611}")
    # neighborhood: G in 590..630
    nb = [g for g in range(590, 631)]
    with torch.no_grad():
        Fnb = np.array([feats(g, GV._factorize(g)) for g in nb], dtype=np.float32)
        vnb = model(torch.tensor(Fnb)).numpy()
    cnb = vnb.mean(axis=0)
    snb = cos_matrix(cnb.reshape(1, -1), E)[0]
    onb = np.argsort(-snb)[:5]
    print(f"  neighborhood 590-630 center: {[(float(snb[i]), names[i]) for i in onb]}")

    # ---- latent center (hidden layer) ----
    with torch.no_grad():
        h = model.net[:-1](Ft).numpy()
    latent_center = h.mean(axis=0)
    # entity hidden reps
    Eh = []
    for name, heb, G in GV.ENTITIES:
        f1 = np.array([feats(G, GV._factorize(G))], dtype=np.float32)
        with torch.no_grad():
            Eh.append(model.net[:-1](torch.tensor(f1)).numpy()[0])
    Eh = np.array(Eh)
    dl = np.linalg.norm(Eh - latent_center, axis=1)
    ol = np.argsort(dl)[:5]
    print("\n=== latent-space center (hidden 64-d) nearest entity ===")
    print(f"  {[(names[i], float(dl[i])) for i in ol]}")

    # ---- permutation control for the NN center ----
    import copy, random
    seats_bak = copy.deepcopy(GV.SEATS); fac_bak = copy.deepcopy(GV.FACTORS)
    rng = random.Random(11)
    christ_hits = 0
    n_perm = 200
    center_names = {}
    for _ in range(n_perm):
        sk = list(GV.SEATS); rng.shuffle(sk)
        tmp = {n: seats_bak[o] for o, n in zip(list(GV.SEATS), sk)}
        GV.SEATS.clear(); GV.SEATS.update(tmp)
        fk = list(GV.FACTORS); rng.shuffle(fk)
        tmpf = {n: fac_bak[o] for o, n in zip(list(GV.FACTORS), fk)}
        GV.FACTORS.clear(); GV.FACTORS.update(tmpf)
        Xp = valence_matrix(recs, variant)
        Ep = entity_matrix(variant)[1]
        cp = Xp.mean(axis=0)
        sp = cos_matrix(cp.reshape(1, -1), Ep)[0]
        nm = entity_matrix(variant)[0][int(np.argmax(sp))]
        center_names[nm] = center_names.get(nm, 0) + 1
        if nm in CHRIST:
            christ_hits += 1
    GV.SEATS.clear(); GV.SEATS.update(seats_bak)
    GV.FACTORS.clear(); GV.FACTORS.update(fac_bak)
    print(f"\n=== permutation control (valence centroid, n={n_perm}) ===")
    print(f"  christ-center rate: {christ_hits/n_perm:.3f}; top: {sorted(center_names.items(), key=lambda x:-x[1])[:6]}")

    report = {
        "train_r2": float(r2), "n": int(n),
        "field_center": field_near,
        "torah_611": near611,
        "torah_neighborhood": [(float(snb[i]), names[i]) for i in onb],
        "latent_center": [(names[i], float(dl[i])) for i in ol],
        "permutation_christ_rate": christ_hits / n_perm,
        "permutation_top": sorted(center_names.items(), key=lambda x: -x[1])[:6],
    }
    json.dump(report, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"\nsaved -> {OUT}")

    # ---------------- visualization ----------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Microsoft YaHei", "SimSun", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    from sklearn.decomposition import PCA

    pca = PCA(n_components=2)
    Z = pca.fit_transform(np.vstack([X, E]))
    Zx, Ze = Z[:len(X)], Z[len(X):]
    sc = X.sum(axis=1)
    fig, axes = plt.subplots(1, 3, figsize=(21, 6))

    ax = axes[0]
    ax.scatter(Zx[:, 0], Zx[:, 1], c=sc, cmap="RdYlGn", s=14, alpha=0.6)
    for i, nm in enumerate(names):
        c = "gold" if nm in CHRIST else ("red" if nm in ("假基督", "假耶利米", "巴比伦", "铁水", "永火") else "black")
        ax.scatter(Ze[i, 0], Ze[i, 1], marker="*", s=160, c=c, edgecolors="black", zorder=5)
        ax.annotate(nm, (Ze[i, 0], Ze[i, 1]), fontsize=8)
    cen = Zx.mean(axis=0)
    ax.scatter(*cen, marker="X", s=200, c="blue", label="exhibit centroid")
    ax.set_title(f"底经 exhibit cloud (n={len(X)}), PCA; color=signed valence")
    ax.legend()

    ax = axes[1]
    # predicted field over G: Christ-axis vs David-axis vs Torah-axis projection
    def proj(v, target):
        t = E[names.index(target)]
        return cos_matrix(v.reshape(1, -1), t.reshape(1, -1))[0, 0]
    ax.plot(Gs, [proj(field[i], "耶稣") for i in range(len(Gs))], label="cos(field, 耶稣)", color="green")
    ax.plot(Gs, [proj(field[i], "大卫") for i in range(len(Gs))], label="cos(field, 大卫)", color="blue")
    ax.plot(Gs, [proj(field[i], "托拉") for i in range(len(Gs))], label="cos(field, 托拉)", color="purple")
    ax.plot(Gs, [proj(field[i], "真理") for i in range(len(Gs))], label="cos(field, 真理)", color="orange")
    ax.axvline(611, color="purple", ls=":", alpha=0.5)
    ax.axvline(386, color="green", ls=":", alpha=0.5)
    ax.set_xlabel("G (gematria value)")
    ax.set_ylabel("cosine to entity")
    ax.set_title("NN predicted pointing field over the number line")
    ax.legend(fontsize=8)

    ax = axes[2]
    # bar: cosine of field center & 611 to each entity
    ents_show = ["耶稣", "弥赛亚", "大卫", "摩西", "托拉", "以色列", "雅巍", "真理", "天国"]
    vals = [float(cos_matrix(field_center.reshape(1, -1), E[names.index(e):names.index(e)+1])[0, 0]) for e in ents_show]
    vals611 = [float(cos_matrix(v611.reshape(1, -1), E[names.index(e):names.index(e)+1])[0, 0]) for e in ents_show]
    xpos = np.arange(len(ents_show))
    ax.bar(xpos - 0.2, vals, width=0.4, label="field center (G=1..2000)")
    ax.bar(xpos + 0.2, vals611, width=0.4, label="611 托拉")
    ax.set_xticks(xpos); ax.set_xticklabels(ents_show, rotation=45, fontsize=8)
    ax.set_title("Cosine to entities: field center vs 托拉")
    ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(FIG, dpi=110)
    print(f"figure -> {FIG}")


if __name__ == "__main__":
    main()
