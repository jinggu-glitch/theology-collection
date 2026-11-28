# Final Verdict on Rule Adoption

Date: 2026-11-28 ｜ Basis: `rule_adoption.py` ｜ User instruction: "adopt one of the real rules from §5 and recompute; if that doesn't work, abandon the modifiers"

---

## 1. Rules adopted

| Modifier | Rule adopted | Definition |
|---|---|---|
| expanded | **milui full spelling** | each letter counted by its name's value (א=אלף=111, ב=בית=412…) — the standard Kabbalistic expansion |
| compressed | **digital root** | standard value's digits summed repeatedly to one digit |
| reduced | **digital root** | as above |

All three are pre-defined, universally applicable, reproducible operations that do not adjust to the instance.

## 2. Recomputation results: all three decompositions fail

| Exhibit | Original modified value | Rule value | Original decomposition | Recomputation |
|---|---|---|---|---|
| L12496 1839 = Passover × Immanuel + 2 | 167 | **619** | 167×11+2 = 1839 | 619×11+2 = **6811** ✗ |
| L12844 258 = Man × David | 43 | **5** | 43×6 = 258 | 5×6 = **30** ✗ |
| L253 1501 = Eve × crucified Yeshua | 79 | **8** | 79×19 = 1501 | 8×19 = **152** ✗ |

**All three readings died.** And L12496 has an extra finding: the natural factorization of 1839 is **3 × 613** — while the corpus itself wrote at L12491 "the whole-verse value is three times 613" (613 = the total number of Torah commandments 248+365). **"167 = Passover's expanded value" is an overlay on top of the real structure the corpus itself acknowledges**: the real structure (3×613) was in the text all along; the overlay (167×11+2) was added afterward.

## 3. Executing the abandonment of modifiers

Per the second half of the user's instruction, the modifiers are abandoned. Affected exhibits degraded to conflict debt (valence algebra V5):

| Exhibit | Original reading | Status |
|---|---|---|
| L12495-12499 | 1839 = Passover(167) × Immanuel(11) + two witnesses | **abandoned**; re-recorded as 1839 = 3×613 (the corpus's own structure) |
| L12843-12846 | 258 = Man(6) × David(43) | **abandoned**; re-recorded as 258 = 2×3×43, 43 has no gloss |
| L252-254 | 1501 = Eve(19) × crucified Yeshua(79) | **abandoned**; re-recorded as 1501 = 19×79, 79 has no gloss |

## 4. Blast radius of the abandonment: 43 and 79 are the corpus's theological wildcards

The dependency scan (which must be run before executing the abandonment) revealed a larger problem: the two abandoned numbers are repeatedly used in the corpus as **labels for different words**:

**43 (13 occurrences, ≥5 with word labels):**
- L12844: 43 = David's (דוד) "compressed" value
- L6676: 43 = "Great" (גָּדוֹל, Gadol) — "life is greatness in the hand"
- L11189: 43 = גָּדוֹל (Gadol, Great) — "witnessing the greatness of love"
- L1600, L2873: 43 as a bare factor (12×43, 10×43)

**79 (27 occurrences, ≥4 with word labels):**
- L254, L6096: 79 = Yeshua's "reduced" value
- L5434: 79 = "the value of Yahweh's name in some permutation"

**167 (6 occurrences, 2 with the same erroneous label):**
- L12496 **and** L13015: two independent uses of "167 = Passover's expanded value" — the same error propagating to two exhibits
- L2085: 167 is וְנֶהֶפְכוּ's standard value (a legitimate computation, not a gloss, unaffected)

**Diagnosis**: this is not three isolated definition gaps but a systemic pattern — **the corpus takes division results (or any needed factor) and attaches the word-name the local theology needs, using modifiers or "some permutation" to paper over it**. 43 is simultaneously David and "Great"; 79 is simultaneously Yeshua and Yahweh. Per V5 (context-indexed glosses), these are **cross-exhibit gloss conflicts**: the same number carrying different word labels in different exhibits, and none reproducible.

## 5. Final status

| Item | Verdict |
|---|---|
| the three modifier rules | **abandoned** (all fail under the adopted real rules) |
| affected exhibits | 3 direct + 4 propagated (L13015 reuses 167; L6676/L11189 use 43 = גָּדוֹל; L5434 uses 79 = a permutation of YHWH's name) = **7 exhibits** degraded to conflict debt |
| corpus benefit | the L12496 exhibit re-recorded as 1839 = 3×613 (the corpus's own real structure surfaces) |
| systemic finding | 43/79 are corpus-level theological wildcards — the modifiers are not three isolated cases but the corpus's routine operation |

**In one sentence**: the experiment of adopting real rules achieved its full purpose — it proved the modifiers are pseudo-rules (all three decompositions failed), executed the abandonment (7 exhibits degraded), and unexpectedly excavated the systemic pattern behind the modifiers (division result + theological labeling). The cost is that the corpus lost the theological readings of seven exhibits; the gain is that those exhibits' decompositions returned to reproducible arithmetic (3×613, 2×3×43, 19×79), the first of which is stronger than the original — 613 is a structure the corpus itself acknowledges.
