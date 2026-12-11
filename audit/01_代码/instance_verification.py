# -*- coding: utf-8 -*-
"""实例验证套件：检验体系自己文档中每一个可复算的解码宣称。

Phase 1: 词值链 —— "Hebrew = a+b+c = total"：字母值是否标准？词值是否等于字母和？
         链和是否等于stated total？
Phase 2: 同一性宣称 —— "N = W的数字/数值"：N 是否等于 W 的标准 gematria？
Phase 3: 因子宣称 —— "N = a × b"：分解是否正确？
Phase 4: 旗舰复合宣称逐个复核（424、2701、949/1426/477、454、671 等）。

判定分三级：REPRODUCED（算术复算通过）/ IMPRECISE（数字真但归属/措辞错）/
FAILED（算术错误）。
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import re
import sys

from paths import SOURCE
SRC = str(SOURCE)
OUT = os.path.join(_BASE, "..", "02_数据", "instance_verification.json")

VAL = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
       "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
       "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}
NIQ = re.compile(r"[\u0591-\u05af\u05b0-\u05bd\u05bf\u05c0-\u05c5\u05c7]")
HEB = r"[\u05d0-\u05ea]"


def gem(word):
    return sum(VAL.get(c, 0) for c in NIQ.sub("", word))


def is_prime(n):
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


def factorize(n):
    f, d = [], 2
    while d * d <= n:
        while n % d == 0:
            f.append(d); n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f


def main():
    text = open(SRC, encoding="utf-8").read()
    lines = text.split("\n")
    lines_clean = [NIQ.sub("", l) for l in lines]  # strip niqqud for matching

    # ---------- Phase 1: word value chains (letter-level + word-level) ----------
    patA = re.compile(rf"^({HEB}+(?:\s+{HEB}+)*)\s*=\s*(\d+(?:\s*\+\s*\d+)+)\s*=\s*(\d+)")
    p1_internal = p1_letter = p1_word = 0
    p1_total = 0
    p1_fails = []
    for ln, line in enumerate(lines_clean):
        m = patA.match(line.strip())
        if not m:
            continue
        p1_total += 1
        words = re.findall(rf"{HEB}+", m.group(1))
        stated_parts = [int(x) for x in re.findall(r"\d+", m.group(2))]
        stated_total = int(m.group(3))
        computed = [gem(w) for w in words]
        # (a) internal arithmetic: parts sum to total?
        if sum(stated_parts) == stated_total:
            p1_internal += 1
        # (b) letter-level: single word with per-letter parts
        if len(words) == 1:
            letters = list(words[0])
            if len(stated_parts) == len(letters):
                letter_vals = [VAL.get(c, 0) for c in letters]
                if stated_parts == letter_vals and sum(letter_vals) == gem(words[0]) == stated_total:
                    p1_letter += 1
                else:
                    p1_fails.append({"line": ln, "type": "letter_value_mismatch",
                                     "word": words[0], "stated": stated_parts,
                                     "standard": letter_vals})
            else:
                p1_fails.append({"line": ln, "type": "letter_count_mismatch",
                                 "word": words[0], "n_stated": len(stated_parts),
                                 "n_letters": len(letters)})
        # (c) word-level: multi-word chain with per-word parts
        elif len(words) == len(stated_parts):
            if stated_parts == computed and sum(computed) == stated_total:
                p1_word += 1
            else:
                p1_fails.append({"line": ln, "type": "word_value_mismatch",
                                 "words": words, "stated": stated_parts, "computed": computed})
        else:
            p1_fails.append({"line": ln, "type": "structure_mismatch",
                             "words": words, "n_stated": len(stated_parts)})
    print(f"=== Phase 1 词值链（n={p1_total}）===")
    print(f"  内部算术（部分和=总值）: {p1_internal}/{p1_total}")
    print(f"  字母级（字母值=标准gematria）: {p1_letter}")
    print(f"  词级（多词链词值正确）: {p1_word}")
    for f in p1_fails[:12]:
        print(f"    line {f['line']}: {f['type']} {f.get('word') or f.get('words')} stated={f.get('stated') or f.get('n_stated')} standard={f.get('standard') or f.get('computed')}")

    # ---------- Phase 2: identity claims "N = W的数字" ----------
    patB = re.compile(rf"(\d{{2,5}})\s*[=＝]\s*[^。\n]{{0,20}}?[（(]({HEB}+)[）)][^。\n]{{0,12}}?(?:的数字|数值|的数目)")
    p2_ok = p2_bad = 0
    p2_fails, p2_ok_list = [], []
    for ln, line in enumerate(lines):
        for m in patB.finditer(line):
            n, w = int(m.group(1)), NIQ.sub("", m.group(2))
            if gem(w) == n:
                p2_ok += 1
                p2_ok_list.append((n, w))
            else:
                p2_bad += 1
                p2_fails.append({"line": ln, "claimed": n, "word": w,
                                 "actual": gem(w), "context": line.strip()[:60]})
    print(f"\n=== Phase 2 同一性宣称（N = W的数字）===")
    print(f"  通过: {p2_ok}  失败: {p2_bad}")
    for f in p2_fails[:15]:
        print(f"    line {f['line']}: 称 {f['claimed']} = {f['word']} 实际 {f['actual']}  | {f['context']}")

    # ---------- Phase 3: factor claims "N = a × b" ----------
    patC = re.compile(r"(\d{2,5})\s*=\s*(\d{1,4})\s*[×x]\s*(\d{1,4})(?!\s*\d)")
    p3_ok = p3_bad = 0
    p3_fails = []
    for ln, line in enumerate(lines):
        for m in patC.finditer(line):
            n, a, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if a * b == n:
                p3_ok += 1
            else:
                p3_bad += 1
                p3_fails.append({"line": ln, "claim": f"{n} = {a} × {b}", "actual": a * b})
    print(f"\n=== Phase 3 因子宣称 ===")
    print(f"  通过: {p3_ok}  失败: {p3_bad}")
    for f in p3_fails[:10]:
        print(f"    line {f['line']}: {f['claim']} (实际 {f['actual']})")

    # ---------- Phase 4: flagship composite claims ----------
    print(f"\n=== Phase 4 旗舰复合宣称复核 ===")
    flags = []

    def check(name, claim, computed, verdict, note=""):
        flags.append({"claim": name, "text": claim, "computed": computed,
                      "verdict": verdict, "note": note})
        print(f"  [{verdict}] {name}: {claim}")
        if note:
            print(f"        {note}")

    # (a) tohu + bohu = 424 = mashiach?
    tohu, bohu = gem("תהו"), gem("בהו")   # בֹהוּ = bet-he-vav (niqqud stripped)
    mashiach, mbd = gem("משיח"), gem("משיח") + gem("בן") + gem("דוד")
    check("tohu+bohu=424=mashiach",
          f"תהו({tohu}) + בֹהוּ({bohu}) = {tohu+bohu}; משיח={mashiach}; משיח+בן+דוד={mbd}",
          f"{tohu}+{bohu}={tohu+bohu}; mashiach={mashiach}; mashiach ben David={mbd}",
          "IMPRECISE" if (tohu + bohu == 424 and mbd == 424 and mashiach != 424) else "FAILED",
          "424 = mashiach BEN DAVID (358+66)，不是 mashiach 本身(358)；语料 line45 归属不精确")

    # (b) Genesis 1:1 first seven words = 2701 = 37 × 73?
    gen11 = "בראשית ברא אלהים את השמים ואת הארץ"
    words = gen11.split()
    tot = sum(gem(w) for w in words)
    check("创1:1首七词=2701=37×73",
          f"首七词合计 = {tot}; 2701 = 37 × 73 = {37*73}",
          f"{tot}; 37×73={37*73}",
          "REPRODUCED" if tot == 2701 and 37 * 73 == 2701 else "FAILED",
          f"逐词: {[gem(w) for w in words]}")

    # (c) Genesis 3:15 chains 949 / 1426 / 477
    w1 = gem("הוא") + gem("ישופך") + gem("ראש")
    w2 = gem("ואתך") + gem("תשופנו") + gem("עקב")
    check("创3:15差值477",
          f"הוא ישופך ראש = 949 (算得 {w1}); ואתך תשופנו עקב = 1426 (算得 {w2}); 差 = {w2-w1}",
          f"{w1}, {w2}, diff={w2-w1}",
          "REPRODUCED" if (w1 == 949 and w2 == 1426 and w2 - w1 == 477) else "FAILED")

    # (d) Genesis 4:8 = 454
    g48 = gem("ויאמר") + gem("קין") + gem("אל") + gem("הבל")
    check("创4:8 = 454", f"ויאמר קין אל הבל = 257+160+37 = 454 (算得 {g48})",
          str(g48), "REPRODUCED" if g48 == 454 else "FAILED")

    # (e) Isaiah 53:5 = 671 (舞蹈论证)
    isa = gem("והוא") + gem("מחלל") + gem("מפשענו")
    check("赛53:5 = 671", f"והוא מחלל מפשענו = 12+108+551 = 671 (算得 {isa})",
          str(isa), "REPRODUCED" if isa == 671 else "FAILED",
          f"逐词: והוא={gem('והוא')}, מחלל={gem('מחלל')}, מפשענו={gem('מפשענו')}")

    # (f) 1501 = 19 × 79; 79 = Yeshua?
    check("1501 = 19×79; 79=耶书亚?", f"19×79 = {19*79}; ישוע={gem('ישוע')}, יהושוע={gem('יהושוע')}",
          f"{19*79}; yeshua={gem('ישוע')}; yehoshua={gem('יהושוע')}",
          "IMPRECISE" if 19 * 79 == 1501 else "FAILED",
          "79 ≠ ישוע(386)/יהושוע(397)；语料称79为'耶书亚的数值缩减'——需定义'缩减'规则（未定义=不可复算）")

    # (g) 477 = 543 - 66?
    ehyeh = gem("אהיה") + gem("אשר") + gem("אהיה")
    check("477 = 我是(543) - 66", f"אהיה אשר אהיה = {ehyeh}; 543-66 = {543-66}",
          f"{ehyeh}", "REPRODUCED" if ehyeh == 543 else "FAILED")

    # summary
    total = p1_total + p2_ok + p2_bad + p3_ok + p3_bad
    repro = p1_internal + p2_ok + p3_ok
    print(f"\n=== 总结 ===")
    print(f"  可复算宣称: {total}；算术通过: {repro}（{100*repro/total:.1f}%）")
    print(f"  Phase1 内部算术: {p1_internal}/{p1_total}  字母级: {p1_letter}  词级: {p1_word}")
    print(f"  Phase2 同一性: {p2_ok}/{p2_ok+p2_bad}  Phase3 因子: {p3_ok}/{p3_ok+p3_bad}")
    n_flags_ok = sum(1 for f in flags if f["verdict"] == "REPRODUCED")
    print(f"  Phase4 旗舰: {n_flags_ok}/{len(flags)} REPRODUCED")

    json.dump({"phase1": {"total": p1_total, "internal": p1_internal, "letter": p1_letter,
                          "word": p1_word, "fails": p1_fails},
               "phase2": {"ok": p2_ok, "bad": p2_bad, "fails": p2_fails},
               "phase3": {"ok": p3_ok, "bad": p3_bad, "fails": p3_fails},
               "phase4": flags},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
