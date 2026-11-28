# -*- coding: utf-8 -*-
"""完整错误清单 + 修复 + 正确重译。"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from instance_verification import gem, factorize

d = json.load(open(os.path.join(_BASE, "..", "02_数据", "instance_verification.json"), encoding="utf-8"))
fails = d["phase1"]["fails"]

print("=== Phase 1 完整失败清单 ===")
wm = [f for f in fails if f["type"] == "word_value_mismatch"]
print(f"词值错误: {len(wm)} 处")
for f in wm:
    ws, st, cp = f["words"], f["stated"], f["computed"]
    diffs = [s - c for s, c in zip(st, cp)]
    print(f"  L{f['line']:5d}  {' '.join(ws)}")
    print(f"         语料值 {st}  正确值 {cp}  差 {diffs}")

print("\n=== 逐词修复与正确重译 ===")
fixes = []


def fix(line, label, words, stated, correct, claim, corrected_claim, note):
    fixes.append({"line": line, "label": label, "words": words,
                  "stated": stated, "correct": correct,
                  "original_claim": claim, "corrected": corrected_claim, "note": note})
    print(f"\n  [{label}] L{line}")
    print(f"    词: {' '.join(words)}")
    print(f"    语料: {stated} -> 正确: {correct}")
    print(f"    原宣称: {claim}")
    print(f"    修正后: {corrected_claim}")
    if note:
        print(f"    注: {note}")


# 1. 创3:15
fix(105, "创3:15 原始福音", ["הוא", "ישופך", "ראש"],
    [12, 436, 501], [12, 416, 501],
    "12+436+501=949; 412+842+172=1426; 差477=543(我是)-66(鞭伤)",
    "12+416+501=929; 427+842+172=1441; 差=512=2^9=8x64(复活位x复活^2)",
    "语料两处词值错误：ישופך +20 (416->436), ואתך -15 (427->412)。修正后差值 512，"
    "原读法'477=我是-鞭伤'不成立；512=2^9 的正确读法是九重二分——二进制纯粹性，或 8x64=双重复活。")
# 2. 创4:8
fix(158, "创4:8 该隐的沉默", ["ויאמר", "קין", "אל", "הבל"],
    [257, 160, 37], [257, 160, 31, 37],
    "257+160+37=454 (钉十字架年份)",
    "257+160+31+37=485=5x97 (恩典x质数97)",
    "语料漏掉 אל(31)。修正后全短语=485；485=5x97，97 是质数无 gloss。"
    "原'454=钉十字架年份'的读法随漏词一起失效。")
# 3. 赛53:5
fix(90, "赛53:5 舞蹈论证展品", ["והוא", "מחלל", "מפשענו"],
    [12, 108, 551], [18, 108, 546],
    "12+108+551=671; 671-386(耶稣)=285=15x19(雅巍x生命)",
    "18+108+546=672=2^5x3x7; 672-386=286=2x11x13; 若去掉 vav: 666=2x3^2x37",
    "语料 מפשענו +5 (546->551)。修正后 671 不存在。666 读数：2x3^2x37=房屋x三一^2x智慧；"
    "286=2x11x13=房屋x假光x独一。原'285=雅巍x生命'不成立。")
# 4. 424 归属
fix(45, "tohu+bohu=424", ["תהו", "בהו"],
    [411, 13], [411, 13],
    "424=基督(משיח)的数字",
    "424=משיח בן דוד (358+66)；משיח 本身=358",
    "归属错误：424 是'弥赛亚本大卫'，不是'弥赛亚'。语料另六处正确使用 358。")
# 5. 爱人如己
fix(6801, "爱人如己 利19:18", ["ואהבת", "לרעך", "כמוך"],
    [852], [414, 320, 86],
    "异象笔记座位表: 852",
    "820=414+320+86 (底经.txt 正确，逐词复核通过)",
    "异象笔记的 852 是错误值；底经.txt 的 820 正确。852-820=32=ב+ל? 无明确来源。")

json.dump(fixes, open(os.path.join(_BASE, "..", "02_数据", "corrections.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"\n\n共 {len(fixes)} 处修复 -> corrections.json")
