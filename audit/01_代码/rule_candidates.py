# -*- coding: utf-8 -*-
"""三个未定义规则的候选测试：פסח->167 (扩大), דוד->43 (压缩), ישוע->79 (缩减)。
测试所有标准 gematria 运算能否复现目标值。
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from instance_verification import gem, factorize

VAL = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
       "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
       "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}
NAME = {"א": "אלף", "ב": "בית", "ג": "גימל", "ד": "דלת", "ה": "הא", "ו": "וו", "ז": "זין",
        "ח": "חית", "ט": "טית", "י": "יוד", "כ": "כף", "ל": "למד", "מ": "מם", "נ": "נון",
        "ס": "סמך", "ע": "עין", "פ": "פא", "צ": "צדי", "ק": "קוף", "ר": "ראש", "ש": "שין", "ת": "תיו"}
ATBASH = {c: chr(0x05d0 + 0x05ea - ord(c)) for c in VAL}
ALPH = list("אבגדהוזחטיכלמנסעפצקרשת")
assert len(ALPH) == 22, len(ALPH)


def milui(word):
    """全拼：每字母以其名字的数值计。"""
    return sum(gem(NAME[c]) for c in word if c in NAME)


def milui_alt(word):
    """全拼变体：ח->חת(408), ט->טית(419) 等用常见名。"""
    alt = {"ח": "חת", "ט": "טית", "ת": "תו", "ג": "גמל", "ז": "זין", "כ": "כף", "פ": "פא",
           "צ": "צד", "ק": "קו", "ר": "רש", "ש": "שינ", "נ": "נונ", "מ": "ממ", "ל": "למד"}
    tot = 0
    for c in word:
        nm = alt.get(c, NAME.get(c, ""))
        tot += gem(nm)
    return tot


def atbash(word):
    return sum(VAL.get(ATBASH[c], 0) for c in word)


def albam(word):
    # א<->י (1st<->11th), ב<->כ, ...
    idx = {c: i for i, c in enumerate(ALPH)}
    return sum(VAL.get(ALPH[(idx[c] + 10) % 22], 0) for c in word)


def achas_beta(word):
    idx = {c: i for i, c in enumerate(ALPH)}
    return sum(VAL.get(ALPH[(idx[c] + 1) % 22], 0) for c in word)


def ordinal(word):
    idx = {c: i + 1 for i, c in enumerate(ALPH)}
    return sum(idx[c] for c in word)


def digit_sum(n):
    return sum(int(d) for d in str(n))


def digit_root(n):
    while n >= 10:
        n = digit_sum(n)
    return n


def digit_prod(n):
    p = 1
    for d in str(n):
        p *= int(d)
    return p


def letter_name_firsts(word):
    return sum(VAL.get(NAME[c][0], 0) for c in word if c in NAME)


METHODS = {
    "标准": gem, "全拼milui": milui, "全拼变体": milui_alt, "AtBash": atbash,
    "Albam": albam, "AchasBeta(+1)": achas_beta, "序号ordinal": ordinal,
    "字母名首字母": letter_name_firsts,
}

CASES = [("פסח", 167, "扩大"), ("דוד", 43, "压缩"), ("ישוע", 79, "缩减"), ("יהושוע", 79, "缩减")]

print("=== 标准方法测试 ===")
print(f"{'词':<10}{'目标':<6}{'标签':<6}" + "".join(f"{m:<14}" for m in METHODS))
for w, target, label in CASES:
    row = f"{w:<10}{target:<6}{label:<6}"
    for m, fn in METHODS.items():
        v = fn(w)
        mark = "*" if v == target else " "
        row += f"{v}{mark:<13}"
    print(row)

# 数字运算（对标准值）
print("\n=== 对标准值的数字运算 ===")
for w, target, label in CASES:
    g = gem(w)
    cands = {"数字根": digit_root(g), "数字和": digit_sum(g), "数字积": digit_prod(g),
             "mod42": g % 42, "mod49": g % 49, "mod14": g % 14, "mod7": g % 7,
             "平方根整": int(g ** 0.5), "g/5": g // 5, "g/4": g // 4}
    hits = [k for k, v in cands.items() if v == target]
    print(f"  {w}({g}) -> {target} [{label}]: 命中 {hits if hits else '无'}  候选值 {cands}")

# 除法来源验证
print("\n=== 除法来源验证（语料的分解语境）===")
checks = [("1839 = 167×11+2", (1839 - 2) // 11, 167), ("258 = 6×43", 258 // 6, 43),
          ("1501 = 19×79", 1501 // 19, 79)]
for label, computed, target in checks:
    print(f"  {label}: 除法得 {computed}, 语料用 {target} -> {'吻合（数值来自除法）' if computed == target else '不吻合'}")

# 测试：这三个数是否能从词的其他形式得到
print("\n=== 词的其它形式测试 ===")
forms = {"פסח": ["פסח", "פסחה", "הפסח", "פסחים", "פסחא"],
         "דוד": ["דוד", "דויד", "דודו", "הדוד"],
         "ישוע": ["ישוע", "יהושוע", "ישועה", "ישועת"],
         "יהושוע": ["יהושוע", "ישוע", "יהושיע"]}
for base, target, label in [("פסח", 167, "扩大"), ("דוד", 43, "压缩"), ("ישוע", 79, "缩减"), ("יהושוע", 79, "缩减")]:
    print(f"  {base} -> {target}:")
    for f in forms[base]:
        vals = f"std={gem(f)} milui={milui(f)} atbash={atbash(f)}"
        print(f"    {f:<8} {vals}")
