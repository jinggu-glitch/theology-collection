# -*- coding: utf-8 -*-
"""采纳真规则并重算：扩大->milui（全拼），压缩/缩减->数字根。
对三处受影响展品重算，检验原读法是否存活；并扫描 167/43/79 在语料中的其他依赖。
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from instance_verification import gem
from rule_candidates import milui, digit_root, digit_sum

from paths import SOURCE
SRC = str(SOURCE)
OUT = os.path.join(_BASE, "..", "02_数据", "rule_adoption_run.json")

print("=== 采纳的规则（预先定义，普遍适用）===")
print("  R-扩大: milui 全拼（每字母以其名字数值计）")
print("  R-压缩: 数字根（逐位相加至一位）")
print("  R-缩减: 数字根（同上）")
print()

results = []


def case(name, line, word, rule_name, rule_fn, old_value, total, divisor, remainder):
    if rule_name == "数字根":
        new = rule_fn(gem(word))          # reduction applies to the standard value
    else:
        new = rule_fn(word)
    old = old_value
    # does the decomposition work with the NEW value?
    fits = (new * divisor + remainder == total)
    # what is the natural decomposition of the total?
    import sympy
    facs = sympy.factorint(total)
    natural = " × ".join(f"{p}^{e}" if e > 1 else f"{p}" for p, e in facs.items())
    results.append({"case": name, "line": line, "word": word, "rule": rule_name,
                    "old_value": old, "new_value": new, "total": total,
                    "divisor": divisor, "remainder": remainder,
                    "decomposition_still_works": fits,
                    "natural_factorization": natural})
    print(f"=== {name} (L{line}) ===")
    print(f"  词 {word}: 原修饰值 {old} -> 规则值 {new} ({rule_name})")
    print(f"  原分解: {total} = {old} × {divisor} + {remainder}")
    print(f"  新分解: {total} = {new} × {divisor} + {remainder} = {new*divisor+remainder} "
          f"-> {'成立' if fits else '不成立'}")
    print(f"  {total} 的自然分解: {natural}")
    print()


case("1839 = 逾越节×以马内利+二见证", 12496, "פסח", "milui", milui, 167, 1839, 11, 2)
case("258 = 人×大卫", 12844, "דוד", "数字根", digit_root, 43, 258, 6, 0)
case("1501 = 夏娃×钉十字架的耶书亚", 253, "ישוע", "数字根", digit_root, 79, 1501, 19, 0)

# blast radius: where else do 167 / 43 / 79 appear as glossed values?
print("=== 依赖扫描：167 / 43 / 79 在语料中的其他出现 ===")
text = open(SRC, encoding="utf-8").read()
for n in (167, 43, 79):
    hits = []
    for i, line in enumerate(text.split("\n")):
        if re.search(rf"\b{n}\b", line) and re.search(r"[=＝×]", line):
            hits.append((i, line.strip()[:80]))
    print(f"  {n}: {len(hits)} 处含 '={n}' 或 '×{n}' 的行")
    for i, l in hits[:6]:
        print(f"    L{i}: {l}")

# 语料自己给 1839 的另一个分解
print("\n=== 1839 的语料内自然分解（L12491）===")
m = re.search(r"全句数值是\s*613\s*的三倍", text)
if m is None:
    raise ValueError("Expected source sentence about 613 was not found")
print(f"  语料自述: '全句数值是613的三倍' -> 1839 = 3 × 613 = {3*613}")
print(f"  613 = 律法诫命总数（248+365）；611+2 = תורה + 房屋")
print(f"  即 1839 的真实结构在语料里本来就写着——'167'读法是叠加的覆盖层")

json.dump(results, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"\nsaved -> {OUT}")
