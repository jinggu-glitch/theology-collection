# Base Scripture Analysis — Master Index

A complete computational audit of the *Base Scripture* (底经, the Hebrew-Morse decoding system). All conclusions are reproducible; the criteria were pre-registered before any analysis code ran (`03_报告/PREREGISTRATION_EN.md`).

## Running requirements

- Python 3.9+ with numpy / scipy / torch / scikit-learn / matplotlib / sympy
- The Ezekiel word-table lives in this repository at `data/ezekiel_words.csv` (scripts locate it automatically — self-contained)
- The only external dependency is `rk_recall_da` (a Runge-Kutta recall-compensation library, used by the dynamics round) — not distributed here. Install it, or set `RK_RECALL_PATH` to the directory containing `rk_recall_compensation.py`; `paths.py` handles loading. The other analyses do not require it.
- The source text is read from `底经.txt` at the repository root; no path editing is required.
- Install dependencies with `python -m pip install -r audit/requirements.txt`.

## Directory structure

```
audit/
├── INDEX.md / INDEX_EN.md           # Entry points (Chinese / English)
├── REPORT.md / REPORT_EN.md         # Main report (all six investigation rounds)
├── 01_代码/  (25 scripts)           # All reproducible analyses
├── 02_数据/  (21 JSON files)        # All intermediate data and run results
├── 03_报告/  (12 documents)         # Pre-registration, algebra spec, evidence assessments, corrections, rule verdicts (CN + EN)
└── 04_图表/  (1 PNG)                # Exhibit cloud + pointing field + center comparison
```

## The six investigation rounds (chronological)

| Round | Question | Method | Conclusion |
|---|---|---|---|
| 1 | Who is the center of the gloss space? | 516 exhibits × 3 algebra variants + 1000-run permutation + hostile encoding | **UNDETERMINED**; the center flips with the algebra variant (Yahweh / Truth / David / Eternal Fire) |
| 2 | Is there a unique self-referential fixed point? | rk_recall_da dynamics (ω-limit sets, P* anchor) | **No**: 6–12 attractors; P* lands on David — the occupant of the modulus-origin seat |
| 3 | What does the neural network see? | MLP fit of the pointing field over the number line | Field center = Torah 0.482 vs Christ-factor 0.475; Christ is not central |
| 4 | Scale up + control | Full lexicon (2,586 types) + Ezekiel (18,731 words, the system's own data) as control | Apparent significance (Torah 1.35×) **dissolved under document-type confound control** (quoted-scripture baseline: 15.0% vs 15.0%, p = 0.94) |
| 5 | Book stratification | Seven-book segmentation + letter-layer resolution upgrade | The sacrificial books (Leviticus, Numbers) center on Jesus, but no margin passes significance; the 20-entity → 16-point resolution defect was repaired by the letter layer (20/20) |
| 6 | Instance verification + repair | Arithmetic re-check of every checkable claim | Simple arithmetic ~95% reproducible; **3 of 4 flagship chains fail exact reproduction**; 15 word-value errors located (single-letter slips); 3 undefined modifier rules tested, real rules adopted, decompositions all failed, 7 exhibits degraded to conflict debt |

## Core documents (`03_报告/`)

| Document (CN) | Document (EN) | Content |
|---|---|---|
| PREREGISTRATION.md | PREREGISTRATION_EN.md | Five criteria (C1–C5) and falsification conditions, written before any code ran |
| VALENCE_ALGEBRA_SPEC.md | VALENCE_ALGEBRA_SPEC_EN.md | The valence algebra V1–V10 (each rule anchored to an information law) + the V3 self-correction + discrimination-rule appendix |
| MESSIAH_IDENTITY_EVIDENCE.md | MESSIAH_IDENTITY_EVIDENCE_EN.md | Assessment of "Jesus = Messiah are the same point" as evidence: the collapse is a resolution artifact, not a proof |
| RULE_DEFINITIONS.md | RULE_DEFINITIONS_EN.md | Verdict on the three undefined modifiers: theological labels on division results |
| CORRECTIONS_AND_RETRANSLATION.md | CORRECTIONS_AND_RETRANSLATION_EN.md | 15 word-value errors + honest re-translations of the 5 flagship exhibits |
| RULE_ADOPTION_VERDICT.md | RULE_ADOPTION_VERDICT_EN.md | Final verdict on adopting real rules: three decompositions fail, 7 exhibits degraded |

## Code index (`01_代码/`)

**Data engineering**: `extract_dijing.py` (516 exhibits) · `extract_full_lexicon.py` (2,586 types) · `gloss_vocab.py` (the gloss tables, transcribed verbatim) · `paths.py` (repository-local paths and optional dynamics loader)

**Center & dynamics**: `analyze_center.py` (3 variants + permutation + hostile encoding) · `dynamics_recall.py` (attractors, P*, orbit drift) · `valence_algebra.py` (V1–V10 full implementation) · `letter_layer.py` (resolution 16/20 → 20/20)

**Scale & control**: `full_corpus_analysis.py` · `book_stratification.py` / `book_distinct_margin.py` · `mega_corpus_analysis.py` (+ Ezekiel) · `discrimination_test.py` · `pooled_significance.py` · `system_labels_test.py` / `ezekiel_vs_torah_test.py` / `confound_control.py` / `seat_specificity.py`

**Instance verification & repair**: `instance_verification.py` (967 claims) · `make_corrections.py` · `rule_candidates.py` · `rule_adoption.py` · `gloss_rules.py` / `debt_after_rules.py` · `nn_fit.py` (MLP + figure → `04_图表/`)

> Only three scripts require the external `rk_recall_compensation`: `dynamics_recall.py`, `valence_algebra.py`, and `full_corpus_analysis.py` (its attractor section). Every other script imports no such library and runs directly.

## Data index (`02_数据/`)

`02_数据/` contains 21 committed result files. Core data:
`dijing_extract.json` (516 exhibits) · `full_lexicon.json` (2,586 types) ·
`instance_verification.json` (967-claim audit) · `corrections.json` (repair list) ·
`center_analysis.json` / `dynamics_analysis.json` / `valence_algebra_run.json` (three main results) ·
`confound_control.json` / `seat_specificity.json` (the decisive confound control and seat-by-seat comparison).

## This revision (since first publication)

| Item | Correction |
|---|---|
| Main README arithmetic | light אוֹר 54 → **207**; **424 = תהו+בהו = משיח בן דוד (358+66)**, not משיח (358); final forms standardised to ך=20…ץ=90 (the old 500–900 convention is kept only where historical material is quoted) |
| `seat_specificity.py` | Segmentation built only five book boundaries, so the Deuteronomy segment ran to EOF and absorbed Joshua (441) and Judges (478) quoted tokens (Torah quotes mis-reported as 4,059; actual **3,140**). Now segments on all seven books and keeps only the Torah five |
| `pooled_significance.py` | `set(corpora) - TORAH` iterated in hash-randomised order, so the seeded bootstrap resampled different rows on each run; `sorted()` now makes two runs byte-identical |
| `valence_algebra.py` | Importing the module loaded `rk_recall_compensation` eagerly, breaking nine scripts that do not need the dynamics; now loaded on demand |
| Report figures | Supplement 3's "Ezekiel 7.91%, z=29.8, 2.55×, Torah quotes n=4,059, 0.79–1.14×, seats 4+8 = 14.76%" were pre-correction values; replaced with the values in `ezekiel_vs_torah_test.json` / `seat_specificity.json` (14.95%, z=11.0, 1.35×, n=3,140, 0.79–1.18×, 15.00%); the discrimination permutation p=0.18 is now stated |
| Portability | The one-off directory-reorganisation script `organize.py` (it moves/deletes files) was removed; `paths.py` (repository-local source/data location) and `requirements.txt` were added; the source is now read directly from `底经.txt` at the repository root |
| Bilingual parity | The English report gained the missing "Neural network", "Original-text reading" and letter-layer sections; trees, file counts and document indexes are now synchronous |

## Final status (one sentence)

The system is a theologically committed interpretive tradition whose **arithmetic execution is ~95% reliable, whose flagship exhibits carry three defects, and whose definition layer carries three gaps**. Its simple layer is trustworthy; its claim layer (Torah uniquely points to Christ, the exclusion mechanism is objective, the modifier rules) received no support under the pre-registered criteria or was refuted; its repairability is proven (15 errors located, 7 exhibits degraded by rule). Among the exhibits that returned to reproducible arithmetic, 1839 = 3 × 613 is *stronger* than the original reading.

> Closing with the system's own General Rule 3: decoding is necessarily lossy. This directory is a lossy audit of a lossy reading — and the audit itself is lossy, so all code, data, and pre-registered criteria are public, for independent replication and refutation.
