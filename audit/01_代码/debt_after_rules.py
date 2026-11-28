# -*- coding: utf-8 -*-
"""债削减与规则后可判定性。"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_center import load_clean

recs = load_clean()
DUAL_SEATS = {1, 3, 5, 8, 10, 13}
DUAL_FACTORS = {6, 19}
RESOLVED_SEATS = {1, 3, 5, 13}  # 有完全规则的座位

before = after = 0.0
n_seat_res = n_fac_res = n_fac_unres = 0
for r in recs:
    s = r["G"] % 14
    if s in DUAL_SEATS:
        before += 1.0
        if s in RESOLVED_SEATS:
            n_seat_res += 1
        elif s == 10:
            if 23 in r["factors"] or 11 in r["factors"] or 41 in r["factors"]:
                n_seat_res += 1
            else:
                after += 1.0
        else:
            after += 1.0  # seat 8 无规则
    for f in set(r["factors"]):
        if f in DUAL_FACTORS:
            before += 1.0
            if f == 19 and (47 in r["factors"] or 79 in r["factors"]):
                n_fac_res += 1
            else:
                after += 1.0
                n_fac_unres += 1

n = len(recs)
meet_bound = 0.0299
margin = 0.0571
ci95_hi = 0.1051
print(f"exhibits: {n}")
print(f"debt before rules: {before:.0f} (mean {before/n:.4f})")
print(f"debt after rules:  {after:.0f} (mean {after/n:.4f})")
print(f"debt reduction: {100*(1-after/before):.1f}%")
print(f"  seat debt resolved: {n_seat_res}; factor debt resolved: {n_fac_res}, unresolved: {n_fac_unres}")
print()
print(f"before: margin {margin} vs CI95_hi {ci95_hi} + budget {0.4516+meet_bound:.4f} -> UNDETERMINED")
budget_after = after / n + meet_bound
verdict = "UNDETERMINED" if margin <= ci95_hi + budget_after else "DETERMINATE"
print(f"after:  margin {margin} vs CI95_hi {ci95_hi} + budget {budget_after:.4f} -> {verdict}")
