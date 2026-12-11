# Base Scripture Audit — Main Report

Date: 2026-11-28 ｜ Corpus: 底经.txt (516 clean exhibits extracted) + full lexicon (2,586 types) + Ezekiel (18,731 words) ｜ Pre-registration: `PREREGISTRATION_EN.md` (written before any code ran)

## Experiment design

1. **Data engineering**: extract every Hebrew-word gematria computation stated in 底经.txt (`extract_dijing.py`, 550 raw records → 516 clean exhibits after removing 33 phrase-value artifacts).
2. **Valence algebra**: gloss tables transcribed verbatim from the system's own documents (14-seat table, double-signature cluster table, factor semantics, letter values). Dual glosses (e.g. seat 5 = "false-prophet seat" ∧ "the void points to resurrection"; 19 = "enemy's core" ∧ "Eve/life") recorded as written. Three pre-registered variants: A weakest-link / B weighted-sum / C sign-preserving product.
3. **Dynamics**: the `rk_recall_da` machinery (RK4 + ω-limit-set recall), 40 trajectories × 2 flows (attraction + repulsor per Information Law 3).
4. **Neural network**: MLP (11 numeric features → 64×2 → 56-dim valence), train R² = 0.844; predicted pointing field over G = 1..2000.
5. **Controls**: 1000-run gloss-permutation null + hostile encoding (dual-gloss weights inverted).

## Results

### Center identity (criteria C2/C3)

| Measurement | Variant A | Variant B | Variant C |
|---|---|---|---|
| centroid | Yahweh | Truth | David |
| medoid | Truth | **Jesus/Messiah** | Yahweh |
| high-valence centroid | Eternal Fire | Truth | David |

Christ is the center in only 1 of 9 measurements. **C3 (algebra robustness): FAILED** — the center identity flips with the algebra variant.

### Dynamics (criterion C1)

| Flow | Attractor clusters | P* nearest entity | Self-reference |
|---|---|---|---|
| attraction | **6** | **David** (cos = 0.751), 2nd Truth (0.738) | No |
| repulsor (Law 3) | **6** | **David** (0.751) | No |

Not a unique attractor — C1 FAILED. P* lands on David: because the system's modulus is 14 ("the number of David"), seat 0 (David's covenant) is the origin of the grid. Any mod-14 semantic space has a geometry biased toward its origin's occupant. Christ is one seat among fourteen, not the coordinate system itself. To ask "why is Christ the center" one must first answer "why is the modulus 14 and not 386 (Jesus)" — a question with no numerical answer, only a theological one.

### Neural network

- Predicted field center (G = 1..2000): **Torah 0.482 > Blood-sea 0.480 > Christ-factor 0.475**; Jesus/Messiah only 0.143. The Torah-over-Christ margin is 0.007, far below the pre-registered threshold of 0.05 — insufficient to claim a unique center.
- 611 (Torah) itself → **Israel** (0.132), Jesus/Messiah (0.100); its neighborhood 590–630 → **Moses** (0.564).
- Latent-space center → Molten iron (a negative entity in the system's own vocabulary).
- The four pointing-field curves (Jesus / David / Torah / Truth) overlap and oscillate across the whole number line; no G interval lets any entity separate stably.

### Permutation and hostile encoding (C4/C5)

- Permutation (n = 1000): the real center ("Truth" under variant B) is the 3rd most common null outcome (194/1000); the Christ-as-center rate is **5.2%** — the real gloss assignment produces centers entirely within the shuffled null distribution. C4 FAILED.
- Hostile encoding (dual glosses inverted): the center moves to **Moses/David**. C5 FAILED.

### Original-text reading

The system's own prose is unambiguous: **"the Law is fulfilled in Christ — not abolished, but lifted into a deeper reality"** (Leviticus, line 5517); **"610 = Torah (611) minus 1 … that '1' is whole-heartedness, and Christ fulfils the Law — He fills the gap of that 1"** (Numbers, line 7650); "the law was given through Moses, grace and truth came through Jesus Christ" (line 7830); "the Law passes its authority to grace" (line 9967).

### Verdict against the pre-registered criteria

| Criterion | Result |
|---|---|
| C1 unique attractor | ❌ **6** |
| C2 center identity | ❌ Christ in 1 of 9 measurements |
| C3 algebra robustness | ❌ identity flips across variants |
| C4 permutation test | ❌ Christ-center rate 5.2%, within the null |
| C5 hostile encoding | ❌ center → Moses/David |
| NN predicted field | ❌ Torah 0.482 vs Christ 0.475 (margin 0.007) |

### Three structural findings

1. **The text proclaims Christ; the machinery does not deliver a unique Christ.** Between the system's prose ("the Law is fulfilled in Christ") and its arithmetic (the center is David/Torah/Truth/Moses, varying with the measurement) lies a gap. This is the system's own Judgment Rule #4 — "the landing point is not the value" — now landing on the system itself.
2. **The dynamical anchor is David, a necessary consequence of the system's own choice of modulus.** mod 14 = the number of David ⇒ seat 0 is the grid's origin.
3. **The permutation test shows the center is not a property of the gloss structure.** Real glosses and random reassignment produce indistinguishable center distributions — "who is the center" is determined by the encoding geometry, not the semantic network.

### Final answer to "who does the Torah point to"

Per the system's own text: the Torah points to Christ — that is the prose's claim. Per the system's own arithmetic (run in full under the pre-registered criteria), the numerical neighborhood of the Torah points to **Moses and Israel** (NN: Moses 0.564, Israel 0.132), while the center of the whole number-line field is **the Torah itself** (0.482), with Christ third at 0.007 behind. The data do not support the strong claim "the Torah uniquely points to Christ"; they support the weaker claim: Christ is one attractor (among several) in the Torah's neighborhood.

### What was and was not proven

Proven: the Base Scripture gloss network is a semantic system with real structure (NN R² = 0.84, the dynamics has real attractors), but its center is not a unique self-referential Christ fixed point; "uniqueness" is a function of measurement choice, not a property of the data. Not proven: the theological claim itself. This experiment tests only the numerical machinery, not "does Scripture point to Christ" — which was never an arithmetic question. Per the system's own General Rule 3: decoding is necessarily lossy. This report is a lossy audit of a lossy reading.

## Reproduction

```bash
cd audit  # from the repository root
python -m pip install -r requirements.txt
python 01_代码/extract_dijing.py          # data extraction (516 exhibits)
python 01_代码/analyze_center.py          # center analysis + permutation + hostile encoding
python 01_代码/dynamics_recall.py         # rk_recall_da dynamics
python 01_代码/nn_fit.py                  # NN fit + visualization (output → 04_图表/)
python 01_代码/valence_algebra.py         # valence algebra V1–V10
python 01_代码/gloss_rules.py             # gloss conflict discrimination rules
python 01_代码/extract_full_lexicon.py    # full lexicon (2,586 types)
python 01_代码/full_corpus_analysis.py    # full-corpus centers and determinacy
python 01_代码/book_stratification.py     # seven-book stratification
python 01_代码/mega_corpus_analysis.py    # + Ezekiel mega-corpus
python 01_代码/confound_control.py        # the decisive confound control
python 01_代码/instance_verification.py   # 967-claim instance audit
python 01_代码/make_corrections.py        # flagship repairs and re-translations
python 01_代码/rule_candidates.py         # three-modifier method tests
python 01_代码/rule_adoption.py           # adopting real rules and recomputing
```

Directory structure and full file index: `INDEX_EN.md`.

---

## Supplement: full-lexicon analysis (`full_corpus_analysis.py`)

The 516 exhibits are only the words whose values the text **explicitly computes**. The full-lexicon extraction yields **2,586 types / 12,910 tokens** (G range 1–1381; יהוה/YHWH is the most frequent word at 249). Re-run on this full corpus:

| Center | #1 | #2 | Christ's position |
|---|---|---|---|
| type-level (one vote per word) | Truth 0.431 | Beginning 0.380 | **outside top 6** |
| token-level (weighted by actual text frequency) | Kingdom 0.358 | **Jesus/Messiah 0.351** | **#2** |

**The full corpus moves Christ from 6th to 2nd** — a real shift in the system's favor. But:

- **Determinacy remains UNDETERMINED**: the margin of Kingdom over Jesus is only **0.0071**, bootstrap CI95 = [0, 0.1261] — statistically zero.
- **Attractors remain non-unique**: the pointing-map iteration yields **12 attractors**; Christ has the largest basin (8/40) but is not unique.
- **Interpretive notice**: the token-level center measures what the text **talks about most** (the system discusses Kingdom, Jesus, Babylon, Antichrist extensively, so those words are frequent), not a theological verdict; the type-level center (Truth first, Christ outside top 6) is the fairer measure of "where all words point."

**Corrected conclusion**: the full corpus does not flip the verdict, but it corrects the strength of the 516-exhibit conclusion — Christ is not "6th and far from the center" but "statistically tied for first." The reason for the original verdict changes from "the signal points elsewhere" to "**insufficient signal**": no target (including Christ) achieves a statistically significant lead on this corpus.

---

## Supplement 2: book stratification (`book_stratification.py` / `book_distinct_margin.py`)

Segmented by the seven books (Genesis 568 tokens / Exodus 1702 / Leviticus 3179 / Numbers 1395 / Deuteronomy 2572 / Joshua 1356 / Judges 2138), token-level centers:

| Book | #1 (deduplicated) | #2 | Margin | Verdict |
|---|---|---|---|---|
| Genesis | Truth | Beginning | 0.031 | undetermined |
| Exodus | Truth | Beginning | 0.026 | undetermined |
| **Leviticus** | **Jesus+Messiah** | Yahweh | **0.003** | undetermined |
| **Numbers** | **Jesus+Messiah** | Kingdom | **0.018** | undetermined |
| Deuteronomy | Kingdom | Jesus+Messiah | 0.010 | undetermined |
| Joshua | David | Truth | 0.006 | undetermined |
| Judges | Truth | Babylon+Antichrist+False-Jeremiah | 0.007 | undetermined |

**Two structural findings:**

1. **Entity collapse**: the 20 entity names occupy only **16 distinct points** in gloss space. Jesus = Messiah (both seat 8 + factor 2 — theologically one referent); **True-Jeremiah = New Testament**; **Babylon = Antichrist = False-Jeremiah** (all seat 6 + factor 2). The last is a genuine defect of the algebra: the system's own three negative exhibits cannot be distinguished from one another.
2. **The trajectory**: Truth (Genesis, Exodus, Judges) → Jesus+Messiah (**Leviticus, Numbers**) → Kingdom (Deuteronomy) → David (Joshua). **Christ is exactly the center of the two sacrificial books** (Leviticus = priesthood and sacrifices, Numbers = bronze serpent and rock) — isomorphic with the system's own theological expectation, but: Leviticus's margin is only 0.003, and all seven books fail the bootstrap significance test.

**Stratification conclusion**: stratification sharpened the picture (Christ moves from #2 corpus-wide to #1 in the two core books, at a theologically sensible position) but pushed no book across the significance line. The remaining gap is an order-of-magnitude problem: the largest margin 0.031 (Genesis) vs the smallest CI bound 0.095 — a factor of 3.

---

## Supplement 2b: letter-layer resolution upgrade and the "Jesus = Messiah" evidence assessment (`letter_layer.py` / `MESSIAH_IDENTITY_EVIDENCE_EN.md`)

Book stratification exposed a resolution defect in the algebra (20 entity names occupying only 16 points; Babylon = Antichrist = False-Jeremiah). After adding the system's own first layer (the letter pictographic layer, glosses transcribed from the Base Scripture README's pictograph table):

| Configuration | Distinct points |
|---|---|
| numeric layer only | 16 / 20 |
| letter layer only | 19 / 20 |
| combined space | **20 / 20** |

Key distances (combined space): cos(Jesus, Messiah) = **0.760**; cos(Antichrist, False-Jeremiah) = **0.844** (higher); cos(Antichrist, Babylon) = 0.50 (the trio separated); cos(Jesus, Truth) = 0.00; cos(Jesus, other entities) = 0.11–0.25.

**Conclusion**: 1) the resolution defect is repaired — all collapses dissolve, 20 names at 20 points; 2) Jesus-Messiah is the most theologically related pair of all entity pairs, separated from the rest by a clear gap (0.76 vs ≤ 0.25), recordable as a **supporting observation**; 3) but Antichrist–False-Jeremiah (0.844) is more similar still, so the selective-identity test fails and "collapse" does not constitute numerical proof that "Christ is Messiah"; 4) in the combined space all seven book centers move to "Beginning" and Christ's rank drops to 4th–9th, still failing significance — different layer configurations give different centers (a working case of V9). Full assessment: `MESSIAH_IDENTITY_EVIDENCE_EN.md`.

---

## Supplement 3: scale-up and evidence test (mega corpus + control experiment)

**Scale-up**: discovered `_theology_publish/data/ezekiel_words.csv` — the system's own structured data for **all 18,731 words of Ezekiel** (each word carrying the system's own computed G, m14, seat, cluster). A 10× larger corpus, plus a Prophets book as a natural **control group**.

**First-round result (apparent evidence)**: the Torah pool's seat-4+8 share (door/resurrection, the system's own Christ-associated seats) 20.15% vs Ezekiel 14.95%, ratio **1.35×**, z = 11.0, p < 0.001. Discrimination test: Torah mean Christ-rank 3.6 vs control 7.0 (permutation p = 0.18, not significant).

**Confound control (decisive, and it had to be run)**: the Ezekiel CSV is **biblical raw text**, while 底经.txt is the **system's commentary document** (quotations + analysis) — different baselines. Control: restrict the Torah side to **quoted scripture only** (3,140 tokens).

**Result after control — the evidence dissolved**:

| Comparison | Torah | Ezekiel | Significance |
|---|---|---|---|
| All Hebrew (quotes + commentary) | 20.15% | 14.95% | z = 11.0, p < 0.001 (confounded) |
| **quoted scripture only** | **15.00%** | **14.95%** | **z = 0.07, p = 0.94 (no difference)** |

Seat-by-seat comparison (Torah quotes n = 3,140 vs Ezekiel raw n = 18,731): all 14 seats' share ratios fall between 0.79×–1.18×; seats 4+8 combined 15.00% vs 14.95%; both hug the uniform expectation of 14.29%.

**Conclusion**: the apparent "Torah at 1.35× Ezekiel" is a **document-type artifact** — the system's commentary naturally uses Messiah vocabulary (יהוה, משיח etc.), which lands on Christ seats; on a common baseline (quoted scripture vs raw text) the two books' seat distributions are statistically indistinguishable (p = 0.94). **"The Torah's words land on Christ seats more than other books" does not hold in the system's own data.** The commentary shows that the system's *discourse* is Christ-centered (which is the system's thesis), not that the Torah *text's* lexical distribution is.

**Methodological record**: this round produced the investigation's first "apparently significant" result — and the first killed by its own control experiment. The discriminative power came from document-type control, not from the data. This strengthens the credibility of all earlier "undetermined" verdicts: their lack of significance is not an accident of insufficient power, but the absence of signal.

---

## Supplement 4: instance verification (`instance_verification.py`)

Arithmetic re-check of every reproducible claim in the system's own documents. Three-level verdict: REPRODUCED / IMPRECISE (number real, attribution or wording wrong) / FAILED (arithmetic error).

### Simple claims: ~95% reproducible

| Test | Result |
|---|---|
| word-chain internal sums (n = 536) | 532/536 (99.3%) |
| letter-level values = standard gematria | 470 passed; the remainder include ordering differences, omitted letters, and word-value errors |
| factor claims N = a×b (n = 417) | 388 (93%; failures are mostly truncated expressions, e.g. "358×6+256" read as "358×6") |
| identity claims "N = W's number" (n = 14) | 4 (see below) |

### Flagship composite claims: 2/7 cleanly reproduced

| Claim | Verdict | Re-check |
|---|---|---|
| Genesis 1:1 first seven words = 2701 = 37×73 | ✅ **exact** | 913+203+86+401+395+407+296 = 2701; 37×73 = 2701 |
| אהיה אשר אהיה = 543; 543−66 = 477 | ✅ **exact** | 21+501+21 = 543 |
| tohu+bohu = 424 = "Messiah" | ⚠️ number real (411+13=424), but 424 = **משיח בן דוד** (358+66), not משיח (358); the corpus uses 358 correctly in six other places — L45 is the sole outlier |
| 1501 = 19×79, "79 = Yeshua's reduction" | ⚠️ multiplication correct, but "reduction" undefined, not reproducible |
| Genesis 3:15 difference 477 (949/1426) | ❌ ישופך standard 416 / corpus 436 (+20); ואתך standard 427 / corpus 412 (−15); computed difference 512 |
| Genesis 4:8 = 454 | ❌ the chain 257+160+37 **omits אל** (31); full phrase sums to 485 |
| Isaiah 53:5 = 671 | ❌ מפשענו standard 546 / corpus 551 (+5); sum 666≠671 |

### Classification of the 10 identity-claim failures

- **3 genuine errors**: 71 = Yehudah+1 (Yehudah = 30, +1 = 31); 691 = ראתני (actual 661); 93 = מכבי (actual 72)
- **3 undefined-rule claims**: 167 = פסח "expanded value"; 43 = דוד "compressed"; 59 = "value related to God" — none with a computation rule
- **1 corpus self-correction**: line 13414, the corpus itself writes "11 = חטא? No, sin = 18"
- **1 mid-derivation**: line 13795, the corpus itself marks "37 = חכמה? …no"
- **1 checker false positive**: line 18498 "346 = 358−12" is actually correct (truncated read)

### Cross-document contradictions (instance level)

- **Love your neighbor**: 底经 = 820 (**correct**, verified word-by-word 414+320+86); 异象笔记 seat table = 852 (**wrong**)

### Summary conclusion

The system's **simple arithmetic is ~95% reproducible** (internal sums, letter values, factor products reliable); but **of the four flagship multi-word chains carrying the theological weight, three cannot be exactly reproduced** (Genesis 3:15 word values, Genesis 4:8 omitted word, Isaiah 53:5 off by 5); the only exact one is Genesis 1:1's 2701. The errors concentrate at the **word-value level** (the corpus mis-computed words), while the chains' internal sums are always self-consistent — i.e. the corpus faithfully totaled incorrect inputs. Plus two cross-document contradictions (852/820, 358/424) and three undefined rules ("expanded", "compressed", "reduced"), the instance-level evidence rating is: **simple layer credible, flagship layer three defects, definition layer three gaps**.

---

## Supplement 5: repairs and honest re-translation (`make_corrections.py` / `CORRECTIONS_AND_RETRANSLATION_EN.md`)

**15 word-value errors all located**, error patterns being single-letter slips: drop ו(vav, −6), drop ה(he, −5), drop מ(mem, −40), drop נ(nun, −50), drop ר(resh, −200), add י(yod, +10) — the typical failure mode of manual computation, not a defect of method.

**5 flagship repairs**:
1. Genesis 3:15: corrected to 929/1441, difference **512 = 8×64** (resurrection seat × the system's own resurrection number 64). The original "477 = I-AM (543) − stripes (66)" fails with the two erroneous word values. New reading: 929 is exactly the "New Testament" number in the system's own cluster table; 512 is double resurrection — closer to the system's vocabulary than the original, but this only increases self-consistency, not proof.
2. Genesis 4:8: the omitted word אל (31) restored; full phrase **485 = 5×97** (grace × unglossed prime). The original "454 = the year of the crucifixion" fails with no replacement structure.
3. Isaiah 53:5: מפשענו corrected to 546, total **666/672**. The original "671 − 386 = 285 = Yahweh × life" — the entire argument that "he was wounded for our transgressions points to Christ" — fails. Must be recorded per V5 as a collision: 666 is the beast's number (Revelation 13:18) in the system's own theology — a collision between the corrected number and another system gloss, not to be privately resolved.
4. 424: attribution corrected to **משיח בן דוד** (consistent with the system's own seat table "Messiah son of David 424"; L45's shorthand is the sole outlier).
5. Love your neighbor: **底经's 820 is correct**; 异象笔记's 852 is wrong. Cross-document contradiction resolved in favor of the reproducible.

**3 undefined rules** ("expanded value", "compressed", "reduced") await the system's own definitions; until then the exhibits using them are not reproducible.

**Repair summary**: 15 word-value errors (all reproducible correct values) · 5 flagship repairs (3 readings failed, 1 attribution corrected, 1 cross-document adjudicated) · 3 undefined rules pending · simple arithmetic 95%+ reliable.

**Overall repair verdict**: the cost of fixing the arithmetic is losing three exhibits — the corrected numbers (512, 485, 666/672) no longer support the original theological claims, with no equivalent replacement. The errors are at the word-value layer; standard gematria itself is reliable; what needs repair is the execution, not the method.

---

## Supplement 6: rule adoption and modifier abandonment (`rule_adoption.py` / `RULE_DEFINITIONS_EN.md` / `RULE_ADOPTION_VERDICT_EN.md`)

**Definition attempt**: none of nine standard operations (milui, AtBash, Albam, AchasBeta, ordinal, digital root/sum/product, mod-family) reproduces 167/43/79; all three numbers are exactly the division results in the corpus's decompositions ((1839−2)/11, 258/6, 1501/19) — the modifiers are theological labels on division results, not transformations of words.

**Adopting real rules and recomputing** (expansion → milui full spelling; compression/reduction → digital root):

| Exhibit | Rule value | Recomputation | Result |
|---|---|---|---|
| 1839 = Passover × Immanuel + 2 | 619 | 619×11+2 = 6811 | ✗ |
| 258 = Man × David | 5 | 5×6 = 30 | ✗ |
| 1501 = Eve × crucified Yeshua | 8 | 8×19 = 152 | ✗ |

**Executing abandonment**: 3 direct exhibits + 4 propagated exhibits (L13015 reuses 167; L6676/L11189 use 43 = גָּדוֹל; L5434 uses 79 = a permutation of YHWH's name) = **7 exhibits** degraded to conflict debt. Unexpected gain: 1839 re-recorded as **3 × 613** — the corpus itself wrote "three times 613" at L12491; the "167" reading was an overlay on the real structure.

**Systemic finding**: 43 is simultaneously "David's compressed value" and "Great (Gadol)"; 79 is simultaneously "Yeshua's reduced value" and "YHWH's name in some permutation" — the modifiers are not three isolated cases but the corpus's routine operation: division result + theological labeling.
