# -*- coding: utf-8 -*-
"""价数代数：The valence algebra for the Base Scripture gloss system.

All tables below are transcribed from the system's OWN documents:
  - 14-seat table (m14 = G mod 14)            [解码系统与异象笔记]
  - double-signature cluster table            [解码系统与异象笔记]
  - factor semantics                          [解码系统与异象笔记 + 底经与舞蹈的论证 + 底经.txt]
  - letter/pictograph values                  [The Base Scripture README]

Semantic dimensions are the system's own gloss vocabulary. Each gloss entry
carries a signed valence (system's own positive/negative: 门/复活/真理/爱 vs
欺骗/假光/无效/兽原料). DUAL glosses (e.g. seat 5 = 假先知位 ∧ "虚空指向复活")
are encoded as the system wrote them: both, with weights by order of appearance.
This dual encoding is not our choice — it is the documented gloss instability.

Algebra variants (pre-registered):
  A min     : weakest-link — element-wise min over all contributions
  B sum     : weighted sum — weight log2(factor) for factors, 1.0 for seat
  C prod    : sign-preserving product of factor valences (seat adds on top)
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import math

# ---------------- 14-seat table (verbatim glosses) ----------------
SEATS = {
    0:  [("约", +1.0), ("归零", +1.0), ("时间预言", +0.5)],
    1:  [("独一", +1.0), ("篡位", -1.0)],                    # 质数双一 / 合数双一 (system's own split)
    2:  [("受苦", +0.5), ("升高", +0.5), ("供应外部", +0.5)],
    3:  [("三一", +0.5), ("邪灵活动", -0.5), ("差一步到门", -0.25)],
    4:  [("门", +1.0), ("进入", +1.0)],
    5:  [("假先知", -1.0), ("虚空", -0.5), ("虚空指向复活", +0.5)],  # dual, as written
    6:  [("人", +0.5), ("巴别", -0.5), ("千年国", +0.5)],
    7:  [("真理", +1.0), ("半完全", -0.25)],
    8:  [("复活", +1.0), ("假冒复活", -0.5)],                # dual, as written
    9:  [("受苦", -0.5), ("律法", +0.5), ("审判之痛", -0.5)],
    10: [("戏服", -0.5), ("爱人如己", +1.0)],                # dual, as written
    11: [("假光", -1.0), ("无效", -1.0)],
    12: [("欺骗", -1.0), ("假见证", -0.75)],
    13: [("爱", +1.0), ("拒绝", -0.5)],                      # dual, as written
}

# ---------------- factor semantics (verbatim) ----------------
# 19 carries TWO glosses in the corpus (敌人核 in 异象笔记; 夏娃/生命 in 舞蹈论证) — both kept.
FACTORS = {
    2:  [("房屋", +0.25)],
    3:  [("三一", +0.5)],
    5:  [("我位", -0.25)],
    6:  [("人", +0.5), ("兽", -0.5)],                        # 人/兽 dual as written
    7:  [("完全签名", +0.5)],
    8:  [("复活第八日", +0.5)],
    10: [("十架手", +0.5)],
    12: [("骗子", -0.5)],
    13: [("独一爱", +0.5)],
    14: [("大卫模数", +0.5)],
    15: [("雅巍简称", +0.5)],
    19: [("敌人核", -1.0), ("夏娃生命", +1.0)],              # documented contradiction
    22: [("字母全集", +0.25)],
    23: [("兽原料", -1.0)],
    26: [("雅巍全名", +0.5)],
    37: [("智慧", +0.5)],
    41: [("母亲", +0.5)],
    42: [("磨具家谱", +0.5)],
    47: [("基督", +1.0)],
    49: [("量尺", +0.5)],
    53: [("石头", +0.25)],
    73: [("智慧之影", +0.25)],
    91: [("磨具加量尺", +0.5)],
}

# ---------------- named entities: the standard vectors ----------------
# (name, hebrew, G) — all G from the system's own documents
ENTITIES = [
    ("耶稣",     "יֵשׁוּעַ",   386),
    ("弥赛亚",   "מָשִׁיחַ",   358),
    ("基督因子", "47",          47),
    ("大卫",     "דָּוִד",      14),
    ("摩西",     "מֹשֶׁה",     345),
    ("托拉",     "תּוֹרָה",    611),
    ("以色列",   "יִשְׂרָאֵל", 541),
    ("雅巍",     "יהוה",       26),
    ("神Elohim", "אֱלֹהִים",   86),
    ("真理",     "אֱמֶת",     441),
    ("天国",     "מַלְכוּת שָׁמַיִם", 886),
    ("起初",     "913",       913),
    ("真耶利米", "271",       271),
    ("新约",     "929",       929),
    ("巴比伦",   "34",         34),
    ("假基督",   "958",       958),
    ("假耶利米", "706",       706),
    ("血海",     "94",         94),
    ("铁水",     "445",       445),
    ("永火",     "447",       447),
]

DIMS = sorted({d for v in SEATS.values() for d, _ in v} | {d for v in FACTORS.values() for d, _ in v})
DIM_IDX = {d: i for i, d in enumerate(DIMS)}


def _vec(pairs):
    v = [0.0] * len(DIMS)
    for d, w in pairs:
        v[DIM_IDX[d]] += w
    return v


def seat_vec(m14):
    return _vec(SEATS[m14])


def factor_vecs(factors):
    out = []
    for f in factors:
        if f in FACTORS:
            v = _vec(FACTORS[f])
            out.append((f, v, math.log2(f)))
    return out


def valence(G, factors, variant="B"):
    """Valence vector of a number under a pre-registered algebra variant."""
    seat = seat_vec(G % 14)
    fv = factor_vecs(factors)
    n = len(DIMS)
    if variant == "A":      # weakest link
        v = list(seat)
        for _, fvec, _ in fv:
            v = [min(a, b) for a, b in zip(v, fvec)]
        return v
    if variant == "B":      # weighted sum
        v = list(seat)
        for _, fvec, w in fv:
            v = [a + w * b for a, b in zip(v, fvec)]
        return v
    if variant == "C":      # sign-preserving product on factors, seat added
        if not fv:
            return list(seat)
        v = list(fv[0][1])
        for _, fvec, _ in fv[1:]:
            v = [a * b for a, b in zip(v, fvec)]
        return [a + b for a, b in zip(v, seat)]
    raise ValueError(variant)


def entity_vectors(variant="B"):
    out = []
    for name, heb, G in ENTITIES:
        out.append((name, heb, G, valence(G, _factorize(G), variant)))
    return out


def _factorize(n):
    f, d = [], 2
    while d * d <= n:
        while n % d == 0:
            f.append(d); n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f


def cosine(a, b):
    na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)
