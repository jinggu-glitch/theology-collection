# -*- coding: utf-8 -*-
"""Phase 1: Extract structured gematria data from 底经.txt.

Extracts: Hebrew tokens with computed gematria totals (from the text's own
"word = a+b+c = total" patterns), plus all standalone "Hebrew = N" glosses.
Output: JSON with word, G, m14, m7, digital_root, prime flag, factorization.
"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import json
import re
import sys

HEB = r"[\u05d0-\u05ea\u05b0-\u05bd\u05be\u05bf\u05c0-\u05c7\u0591-\u05af\u05b1-\u05c7]"
from paths import SOURCE
SRC = str(SOURCE)
OUT = os.path.join(_BASE, "..", "02_数据", "dijing_extract.json")

# standard gematria letter values (final forms = same value; the system excludes
# final forms in its own rule, we record raw sums here)
VAL = {"א":1,"ב":2,"ג":3,"ד":4,"ה":5,"ו":6,"ז":7,"ח":8,"ט":9,"י":10,
       "כ":20,"ך":20,"ל":30,"מ":40,"ם":40,"נ":50,"ן":50,"ס":60,"ע":70,
       "פ":80,"ף":80,"צ":90,"ץ":90,"ק":100,"ר":200,"ש":300,"ת":400}

def gem(word):
    return sum(VAL.get(c, 0) for c in word)

def is_prime(n):
    if n < 2: return False
    if n < 4: return True
    if n % 2 == 0: return False
    i = 3
    while i * i <= n:
        if n % i == 0: return False
        i += 2
    return True

def factorize(n):
    f, d = [], 2
    while d * d <= n:
        while n % d == 0:
            f.append(d); n //= d
        d += 1
    if n > 1: f.append(n)
    return f

def dr(n):
    while n >= 10:
        n = sum(int(c) for c in str(n))
    return n

def clean(h):
    # strip niqqud for identity key, keep for display
    return re.sub(r"[\u0591-\u05c7]", "", h)

def main():
    text = open(SRC, encoding="utf-8").read()
    lines = text.split("\n")
    records = {}

    # Pattern A: "Hebrew = a+b+c = total"  (the text's own computations)
    patA = re.compile(rf"^({HEB}+(?:\s+{HEB}+)*)\s*=\s*(\d+(?:\s*[+×]\s*\d+)*)\s*=\s*(\d+)")
    # Pattern B: "Hebrew = N"
    patB = re.compile(rf"({HEB}+)\s*=\s*(\d+)")
    # Pattern C: "合计 ... = N" -> attach to preceding hebrew words on same/prev line
    patC = re.compile(r"合计\s*(?:的?数值)?\s*=\s*(\d+)")

    for ln, line in enumerate(lines):
        m = patA.match(line.strip())
        if m:
            heb_part = m.group(1)
            total = int(m.group(3))
            # take the LAST hebrew word of the chain as the unit, and the whole phrase
            words = re.findall(rf"{HEB}+", heb_part)
            key = clean(" ".join(words))
            records[key] = {"hebrew": " ".join(words), "G": total, "line": ln, "src": "chain"}
            continue
        m = patC.search(line)
        if m:
            # attach to hebrew words found on this line or previous 2 lines
            ctx = " ".join(lines[max(0,ln-2):ln+1])
            words = re.findall(rf"{HEB}+", ctx)
            if words:
                key = clean(" ".join(words[-2:]))
                if key not in records:
                    records[key] = {"hebrew": " ".join(words[-2:]), "G": int(m.group(1)), "line": ln, "src": "sum"}
            continue
        for m in patB.finditer(line):
            h, n = m.group(1), int(m.group(2))
            key = clean(h)
            if len(key) < 2:
                continue
            if key not in records:
                records[key] = {"hebrew": h, "G": n, "line": ln, "src": "gloss"}
            # verify the stated value against our own computation; flag mismatches
            ours = gem(clean(h))
            if ours != n:
                records[key]["stated"] = n
                records[key]["computed"] = ours

    out = []
    for key, r in records.items():
        G = r["G"]
        out.append({
            "key": key, "hebrew": r["hebrew"], "G": G,
            "m14": G % 14, "m7": G % 7, "dr": dr(G),
            "prime": is_prime(G), "factors": factorize(G),
            "line": r["line"], "src": r["src"],
            **({"stated": r["stated"], "computed": r["computed"]} if "stated" in r else {}),
        })
    out.sort(key=lambda x: x["line"])
    import os
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"extracted {len(out)} records -> {OUT}")
    mism = [r for r in out if "stated" in r]
    print(f"stated-vs-computed mismatches: {len(mism)}")
    for r in mism[:10]:
        print("  ", r["hebrew"], "stated", r["stated"], "computed", r["computed"], "line", r["line"])

if __name__ == "__main__":
    main()
