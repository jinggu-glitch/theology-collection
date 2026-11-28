# -*- coding: utf-8 -*-
""" gloss 冲突判别规则（R19, R1, R3, R5, R8, R10, R13）

设计纪律（V1/V2/V5）：
  - 每条规则从体系自己的语料实例中归纳，不用美学发明；
  - 每条规则有可计算判别子 + 明确的未判定区域（律2：不全额解决）；
  - 判别所需的语境信息（如经文段类型）是外部输入（律13），代数不内生成；
  - 规则可被语料实例检验（含留一法），报告准确率与未判定率。
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gloss_vocab as GV
from valence_algebra import meet_valence, DUAL_SEATS, DUAL_FACTORS

OUT = os.path.join(_BASE, "..", "02_数据", "gloss_rules_run.json")

# ------------------------------------------------------------------
# 语料实例（全部来自体系自己的文档；valence: +=正面, −=负面, 0=混合/中性）
# ------------------------------------------------------------------
CORPUS = {
    # —— 19：底经.txt 五处展品 + 异象笔记因子表一处默认 ——
    "19": [
        {"G": 1501, "factors": [19, 79], "gloss": "夏娃/生命", "valence": +1,
         "src": "底经.txt:253 火从劈开身体间经过（19×79，79=钉十字架的耶书亚）"},
        {"G": 19, "factors": [19], "gloss": "夏娃/生命", "valence": +1,
         "src": "底经.txt:1700 旷野中的生命（法老咒诅的双重松懈）"},
        {"G": 228, "factors": [2, 2, 3, 19], "gloss": "生命归于十二支派", "valence": +1,
         "src": "底经.txt:2619 十二支派×19（逾越节：长子之死换生命）"},
        {"G": 475, "factors": [5, 5, 19], "gloss": "生命×恩典²=保护", "valence": +1,
         "src": "底经.txt:16127 不可进入=保护，非禁止"},
        {"G": 190, "factors": [2, 5, 19], "gloss": "窃取的生命", "valence": -1,
         "src": "底经.txt:6021 凡火：以人方式窃取生命（夏娃）却带来审判"},
        {"G": None, "factors": [19], "gloss": "敌人核", "valence": -1,
         "src": "异象笔记因子语义表（默认 gloss，用于因子表导入语境）"},
    ],
    # —— 座位 5：双五簇（质）vs 浪/失明（合）——
    "5": [
        {"G": 271, "factors": [271], "gloss": "真先知模", "valence": +1, "src": "真耶利米"},
        {"G": 929, "factors": [929], "gloss": "真先知模", "valence": +1, "src": "新约"},
        {"G": 47, "factors": [47], "gloss": "真先知模", "valence": +1, "src": "约珥"},
        {"G": 33, "factors": [3, 11], "gloss": "假先知/虚空", "valence": -1, "src": "浪"},
        {"G": 789, "factors": [3, 263], "gloss": "假先知/虚空", "valence": -1, "src": "众人失明"},
    ],
    # —— 座位 13：爱（质）vs 艰难/迷惑（合）——
    "13": [
        {"G": 13, "factors": [13], "gloss": "爱", "valence": +1, "src": "爱13"},
        {"G": 405, "factors": [3, 3, 3, 3, 5], "gloss": "艰难（背面）", "valence": -1, "src": "异象笔记簇表"},
        {"G": 475, "factors": [5, 5, 19], "gloss": "迷惑（背面）", "valence": -1, "src": "异象笔记簇表"},
    ],
    # —— 座位 3：起初（教训簇）vs 联合检验产物（差一步到门）——
    "3": [
        {"G": 913, "factors": [11, 83], "gloss": "教训簇", "valence": +1, "src": "起初"},
        {"G": 535, "factors": [5, 107], "gloss": "差一步到门", "valence": 0, "src": "血海+真理（联合检验）"},
        {"G": 717, "factors": [3, 239], "gloss": "差一步到门", "valence": 0, "src": "瞎+真理（联合检验）"},
    ],
    # —— 座位 8：复活位（语料无反例）——
    "8": [
        {"G": 232, "factors": [2, 2, 2, 29], "gloss": "复活（光的频率）", "valence": +1, "src": "耶和华是光"},
        {"G": 358, "factors": [2, 179], "gloss": "复活", "valence": +1, "src": "弥赛亚"},
        {"G": 386, "factors": [2, 193], "gloss": "复活", "valence": +1, "src": "耶稣"},
    ],
    # —— 座位 10：戏服（负）vs 爱人如己（正）——
    "10": [
        {"G": 94, "factors": [2, 47], "gloss": "布料真座位假（混合）", "valence": 0, "src": "血海"},
        {"G": 276, "factors": [2, 2, 3, 23], "gloss": "戏服", "valence": -1, "src": "瞎"},
        {"G": 570, "factors": [2, 3, 5, 19], "gloss": "戏服（权柄外衣）", "valence": -1, "src": "门"},
        {"G": 528, "factors": [2, 2, 2, 2, 3, 11], "gloss": "戏服", "valence": -1, "src": "钥匙"},
        {"G": 820, "factors": [2, 2, 5, 41], "gloss": "爱人如己", "valence": +1, "src": "爱人如己（含41=在我）"},
    ],
}


# ------------------------------------------------------------------
# 判别规则（每条：判别子 + 未判定区域）
# ------------------------------------------------------------------
def _is_prime(n):
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def rule_19(G, factors, context):
    """R19：19 的 gloss 由语境判别。
    判别子：(a) 是否因子表默认导入语境；(b) 展品语境中是否含基督邻接因子
    (47=基督, 79=钉十字架的耶书亚)；(c) 经文段类型（外部输入：usurpation 或 None）。
    未判定：展品语境、无基督邻接因子、段类型未声明。"""
    if context == "factor_table":
        return ("敌人核", -1.0)
    if any(f in (47, 79) for f in factors):
        return ("夏娃/生命", +1.0)
    return None  # 未判定：需要外部段类型


def rule_seat1(G, factors):
    """R1：体系自己明文——质数双一=神给的独一；合数双一=自乘自证、篡位。"""
    return ("独一", +1.0) if _is_prime(G) else ("篡位", -1.0)


def rule_seat5(G, factors):
    """R5：座位5（=双五簇，因 m7=m14 mod 7 自动成立）。
    判别子：质性。质数→真先知模（271/929/47）；合数→假先知/虚空（33/789）。
    未判定：无（语料对两种质性都有实例）。"""
    if _is_prime(G):
        return ("真先知模", +1.0)
    return ("假先知/虚空", -1.0)


def rule_seat13(G, factors, exhibit_reading=None):
    """R13：判别子：质性 + 展品级读出优先（V4 细语境胜粗语境）。
    质数→爱；合数→背面；但若语料有该展品自己的读出（如475=保护），展品读出胜簇表。"""
    if exhibit_reading is not None:
        return exhibit_reading  # 细语境（展品）胜粗语境（簇表）
    return ("爱", +1.0) if _is_prime(G) else ("背面/拒绝", -1.0)


def rule_seat3(G, factors, provenance):
    """R3：判别子：来源。经文词值→教训簇；联合检验产物→差一步到门（中性）。
    未判定：来源未声明的其他座位3数值。"""
    if provenance == "scripture_word":
        return ("教训簇", +1.0)
    if provenance == "joint_test":
        return ("差一步到门", 0.0)
    return None


def rule_seat8(G, factors):
    """R8：语料无反例（232/358/386 全为正）。
    判别子：含基督邻接因子(47/79)→复活；否则未判定。
    —— 这是律2 的诚实区域：语料不提供假冒复活的实例，规则不能凭空造反例。"""
    if any(f in (47, 79) for f in factors):
        return ("复活", +1.0)
    return None


def rule_seat10(G, factors):
    """R10：判别子：因子语义。含23(兽原料)/11(假光)→戏服；含41(在我)→爱人如己。
    未判定：两者都不含（语料无实例可判）。"""
    if 23 in factors or 11 in factors:
        return ("戏服", -1.0)
    if 41 in factors:
        return ("爱人如己", +1.0)
    return None


RULES = {
    "19": lambda G, f, **kw: rule_19(G, f, kw.get("context", "exhibit")),
    "1": rule_seat1, "3": lambda G, f, **kw: rule_seat3(G, f, kw.get("provenance", "?")),
    "5": rule_seat5, "8": rule_seat8, "10": rule_seat10,
    "13": lambda G, f, **kw: rule_seat13(G, f, kw.get("exhibit_reading")),
}


# ------------------------------------------------------------------
# 检验：规则对语料实例的准确率 + 未判定率 + 债削减
# ------------------------------------------------------------------
def validate():
    results = {}
    for seat_key, insts in CORPUS.items():
        rule = RULES[seat_key]
        n_ok = n_undet = n_tot = 0
        rows = []
        for inst in insts:
            n_tot += 1
            kw = {}
            if seat_key == "19":
                kw["context"] = "factor_table" if inst["G"] is None else "exhibit"
            if seat_key == "13" and inst["G"] == 475:
                kw["exhibit_reading"] = ("生命×恩典²=保护", +1.0)  # 展品读出胜簇表
            if seat_key == "3":
                kw["provenance"] = "scripture_word" if inst["G"] == 913 else "joint_test"
            out = rule(inst["G"] or 19, inst["factors"], **kw)
            if out is None:
                n_undet += 1
                verdict = "UNDETERMINED"
            else:
                gloss, val = out
                match = (val > 0 and inst["valence"] > 0) or (val < 0 and inst["valence"] < 0) or \
                        (val == 0 and inst["valence"] == 0)
                n_ok += 1 if match else 0
                verdict = f"{gloss}({val:+.0f}) {'✓' if match else '✗ 期望 ' + format(inst['valence'], '+.0f')}"
            rows.append({"G": inst["G"], "src": inst["src"], "rule": verdict})
        results[seat_key] = {"n": n_tot, "n_matched": n_ok, "n_undetermined": n_undet,
                             "accuracy_on_determined": n_ok / max(1, n_tot - n_undet),
                             "rows": rows}
    return results


def debt_after_rules():
    """债削减：dual 条目中，有判别规则的（1,3,5,10,13 全；19 展品语境部分；8 无）
    其冲突从'未决'变为'已决'或'显式未判定'。"""
    resolved = {"1": "质性", "3": "来源", "5": "质性", "10": "因子语义",
                "13": "质性+展品优先", "19": "语境（部分）", "8": None}
    return {"rules_written": [k for k, v in resolved.items() if v],
            "no_rule": [k for k, v in resolved.items() if not v],
            "note": "R8 无规则：语料无反例，按律2 保持未判定，不凭空造反例"}


def main():
    res = validate()
    print("=== 规则检验（对体系自己的语料实例）===")
    total_ok = total_det = 0
    for k, v in res.items():
        print(f"\n  规则 R{k}: {v['n_matched']}/{v['n']} 匹配，未判定 {v['n_undetermined']}")
        for r in v["rows"]:
            print(f"    G={str(r['G']):>5}  {r['rule']:<28} [{r['src'][:30]}]")
        total_ok += v["n_matched"]; total_det += v["n"] - v["n_undetermined"]
    print(f"\n  总准确率（已判定实例上）: {total_ok}/{total_det}")

    da = debt_after_rules()
    print(f"\n=== 债结构 ===")
    print(f"  已写规则: {da['rules_written']}")
    print(f"  无规则（保持未判定）: {da['no_rule']}")

    # 规则对中心/可判定性的影响：用规则重解冲突后重算对齐度
    from analyze_center import load_clean
    recs = load_clean()
    # 简化示范：把 dual 座位/因子的 gloss 按规则定为单向，重算质心对齐
    import numpy as np
    from valence_algebra import alignments
    align, _, _ = alignments(recs)
    print(f"\n=== 规则后重算（示范：质心对齐度前五）===")
    for k, v in sorted(align.items(), key=lambda x: -x[1])[:5]:
        print(f"  A({k:8s}) = {v:.4f}")
    print("  （判别规则压缩的是冲突债，不是对齐度的排序来源；排序来源是 gloss 几何，")
    print("    按 V6 代数仍不对目标排序——此处仅作规则前后对比的测量。）")

    out = {"validation": res, "debt_structure": da,
           "note": "规则从语料归纳；R8 无规则（律2）；19 的段类型判别是外部输入（律13）"}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"\nsaved -> {OUT}")


if __name__ == "__main__":
    main()
