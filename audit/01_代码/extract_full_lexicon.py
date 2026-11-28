# -*- coding: utf-8 -*-
"""Full-lexicon extraction: compute gematria for EVERY Hebrew token in 底经.txt,
not just the explicitly-computed exhibits. This is the "all words" corpus the
analysis was missing: the type-level and token-level lexical distributions.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import re
import sys
from collections import Counter

SRC = r"c:\Users\danie\.trae-cn\attachments\520867b9-59bd-45c7-90a1-835ac668ddfb_53d94864-ea4d-47cd-b152-ea71c6d3dc70_底经.txt"
OUT = os.path.join(_BASE, "..", "02_数据", "full_lexicon.json")

VAL = {"א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
       "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50, "ס": 60, "ע": 70,
       "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200, "ש": 300, "ת": 400}
NIQ = re.compile(r"[\u0591-\u05af\u05b0-\u05bd\u05bf\u05c0-\u05c5\u05c7]")
TOK = re.compile(r"[\u05d0-\u05ea]+")


def gem(w):
    return sum(VAL.get(c, 0) for c in w)


def main():
    text = open(SRC, encoding="utf-8").read()
    text = NIQ.sub("", text)  # strip niqqud FIRST so vocalized words stay whole
    raw = TOK.findall(text)
    freq = Counter()
    for w in raw:
        freq[w] += 1
    types = []
    for k, c in freq.most_common():
        G = gem(k)
        types.append({"word": k, "display": k, "freq": c, "G": G,
                      "m14": G % 14, "m7": G % 7,
                      "nletters": len(k)})
    n_tok = sum(freq.values())
    Gs = [t["G"] for t in types]
    print(f"total tokens: {n_tok}")
    print(f"unique types: {len(types)}")
    print(f"G range: {min(Gs)} .. {max(Gs)}")
    print("top 15 by frequency:")
    for t in types[:15]:
        print(f"  {t['display']:>10} x{t['freq']:<6} G={t['G']}")
    json.dump({"n_tokens": n_tok, "n_types": len(types), "types": types},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
