# The Valence Algebra V — Formal Specification (fully compliant with the 28 Information Laws)

> Design constraint: every rule is annotated with the law it serves. Any design that violates a law is rejected — **including the design "let Christ be the unique center"** (it violates Law 13; see V6).

## 0. Basic setup

**Layers (Law 2.1 Hierarchical Reality).** Four layers, in descending order:

| Layer | Content | The system's own table |
|---|---|---|
| L₀ semantic | entity set E (Jesus 386, Messiah 358, David 14, Torah 611, Israel 541, Yahweh 26, Truth 441 …) | cluster table, exhibit prose |
| L₁ seat | s ∈ {0..13} | the 14-seat table |
| L₂ factor | f ∈ {2,3,5,6,7,8,10,12,13,14,15,19,22,23,26,37,41,42,47,49,53,73,91} | factor semantics table |
| L₃ numeric | the integer G with its arithmetic (m14, m7, digital root, factorization) | all computation |

Descent map π: G ↦ (m14, factor multiset, digital root) ↦ gloss vector. Descent is one-way and lossy (Law 6).

**Valence vectors.** Each layer element carries a signed valence vector v ∈ ℝ^d over the system's own gloss vocabulary. Dual glosses (seat 5 = false-prophet ∧ "the void points to resurrection") are recorded as written, as pairs (v⁺, v⁻).

## V1 Externality of the judge (serves Law 1 Distinction)

The gloss assignment (number→valence, seat→valence, factor→valence) is **not computed; it is declared**. The algebra receives the gloss database as external input and never generates it internally. Any construction in which "the system proves its own glosses" is forbidden.

*Corollary: this algebra cannot certify its input.*

## V2 Descent only, never ascent (serves Law 6 Downward Irreversibility)

The algebra performs only downward projections: numeric layer → gloss. **Reverse inference is forbidden**: one may not infer "G points to t" from "G's valence vector is close to t." The valence vector is a downward projection (lossy decoding) of the number, not an upward recovery of the entity.

*Corollary: "who does the Torah point to" is not a legal output form of this algebra; the legal output is "the consistency measurement of the Torah's numerical neighborhood against each declared target."*

## V3 Union composition (serves Law 6 + Law 10 Precision-Robustness)

For the relation between factor valences and product valence, when N = ∏fᵢ:

    v(N) = seat_vec(N mod 14) + Σᵢ v(fᵢ)     (union: all glosses retained side by side)

Rationale: the system's own documented practice is **conjunctive listing** — "33 = 3 × 11. Contains the factors of 'trinity/one-step-from-the-door' (3) and 'false-light/invalid' (11)." Glosses are not merged, not minimized; all are listed; conflicts remain visible as mixed-valence vectors.

**Correction record (this specification's first self-correction)**: V3's first version used lattice meet (pointwise min), justified by "the product's divisibility lattice is the meet of the factors' constraints." Post-run measurement showed this rule **swallowed the seat layer** — factor vectors are sparse, and after taking the min the seat glosses were almost entirely zeroed (L(π_factor) = 0, i.e. the composite valence was 100% factor-determined). This contradicts the corpus's own practice of treating the 14-seat table as the core gloss layer. Per V1 (the judge is external — corpus practice is the judge), the canonical composition was changed to union; meet is demoted to a robustness bound of the precision envelope (V9).

**Cost declaration (Law 10)**: union retains all glosses (high precision), but interpreting mixed-valence vectors depends on context (low robustness). The meet bound and product bound are reported alongside; the three-way disagreement is the algebra's own uncertainty.

*Corollary: the algebra outputs one canonical valence plus two bounds, not a "truth value."*

## V4 Layer-conflict adjudication by translation loss (serves Law 9.1 + 9.2)

When the seat layer and factor layer conflict (e.g. the Double-Five cluster — prime factors say "true-prophet modulus," seat 5 says "false-prophet seat"), **no voting, no tradition — the measured L(π)**:

    L(π) = max over equivalence classes of the total variation of gloss vectors (translation loss, the exchange-diagram criterion)

Layer-conflict rule: **the projection with the smaller translation loss wins**; the winning margin and both L values are recorded. The seat map (14 classes) and the factor map have different granularity, so both losses must be measured; this specification does not preselect a winning layer. If on some exhibit set the seat layer's loss is smaller, the seat layer wins there.

*Corollary: layer-conflict adjudication is a reproducible measurement, not a matter of taste.*

## V5 Context-indexed glosses (serves Law 11 + Law 1)

Multiple glosses on the same number (19 = enemy's core ∧ Eve/life) **cannot be merged** (Law 11: multiple observers' descriptions cannot be losslessly merged). Rules:

- A gloss's scope is the (number, context) pair; context = the table it was used in, the exhibit it appeared in;
- **Cross-context import is forbidden**: the "19 = enemy's core" from the anomaly-notes factor table cannot be borrowed by the 671 exhibit of the Base-Scripture-and-Dance argument;
- When a new context contains a number with no gloss, the algebra outputs a **conflict set** {v⁺, v⁻} and a **conflict debt** (the external information needed to resolve it);
- The conflict debt counts toward the total uncertainty budget and participates in V7's determination.

*Corollary: the algebra's gloss conflicts are not defects but quantified boundaries (Law 2 Necessary Incompleteness: "undetermined" is a legal output).*

## V6 Direction is externally given (serves Law 13 Non-Internalizable Direction)

**The algebra does not compute direction.** "Whom these numbers point to" is not an output of the algebra — direction must be declared externally. The algebra's only directional output is a **consistency measurement**: given an externally declared target t,

    A(t) = ⟨mean_v(v(G) over exhibits), profile(t)⟩   (alignment)

The algebra may compute A(t) for each declared target, but **ranking the targets is forbidden** — ranking is internalizing direction, exactly the construction the system's own General Rule #1 exists to prevent.

*Corollary: this algebra is structurally incapable of outputting "the unique center is Christ." This is not a failure; it is Law 13's requirement.*

## V7 Determinacy test (serves Law 1 + 2 + 9.1)

For the proposition "the corpus uniquely determines target t":

    determinate ⟺ A(t) − max_{t'≠t} A(t') > uncertainty budget
    uncertainty budget = L(π_seat) + L(π_factor) + total conflict debt

The signal must exceed the measured noise floor. A lead below the noise floor is reported as "undetermined."

## V8 Orbit, not occupation (serves Law 3 + Law 7)

The self-referential fixed point (a valence vector that is its own referent) is a **repulsor**, not an endpoint. The algebra outputs the orbit radius (residual drift), never claiming to have arrived. Measured with the rk_recall_da recall machinery: drift → 0 as T_baseline → ∞, but never 0 (created limits).

*Corollary: if a "complete self-referential fixed point" exists, it exists as something orbited, not occupied.*

## V9 Family, not merge (serves Law 11)

The outputs of variants A (meet) / B (weighted sum) / C (sign-preserving product) **cannot be averaged**. The algebra reports the three side by side and their pairwise disagreement. The disagreement itself is data: large disagreement = the conclusion is sensitive to the algebra choice.

## V10 Meaning in the gap (serves Law 12)

The algebra's final output is not any within-layer valence, but the **inter-layer relations**: translation loss, conflict debt, alignment, orbit radius. Meaning is registered in these relations, not in any single G.

---

## What the algebra can and cannot output (summary)

| Question | Can the algebra answer? | Form |
|---|---|---|
| How do factor valences compose? | ✅ | union (V3) + meet/product bounds |
| How are gloss conflicts adjudicated? | ✅ | context-indexed + conflict debt (V5) |
| Which layer overrides on layer conflict? | ✅ | smaller translation loss wins, measured (V4) |
| Who is the unique center? | ❌ | violates Law 13; only alignments per declared target (V6) |
| Does the corpus uniquely determine some target? | ✅ | determinacy test: signal > noise floor (V7) |
| Does a complete self-referential fixed point exist? | ⚠️ | only the orbit radius is reported, never occupation (V8) |

---

## Run results (`valence_algebra.py`, 2026-11-28, n = 516 exhibits)

| Rule | Measured output |
|---|---|
| V4 layer-conflict adjudication | L(π_seat) = 0.335 < L(π_factor) = 0.728 → **seat layer wins** (margin 0.393). Note: under the meet composition the adjudication reverses (factor layer wins) — the adjudication is a function of the composition rule, exactly why V4 demands measurement rather than axiom |
| V5 conflict debt | all 8 dual entries (seats 1,3,5,8,10,13; factors 6,19) have TV distance 1.0 (the positive and negative gloss sub-distributions are completely disjoint); mean debt 0.452 |
| V6 alignments | Truth 0.437 > David 0.380 > Beginning 0.354 > Yahweh 0.336 > Eternal Fire 0.318 > **Jesus/Messiah 0.318 (6th)** |
| V7 determinacy | margin 0.057 < bootstrap CI95 upper 0.105 + systematic budget 0.481 → **UNDETERMINED** |
| V8 self-reference | the pointing map has 20 trivial fixed points (the entity profiles themselves, by construction); 40 trajectories fall into **10 attractors**, the two largest basins being Christ-factor (7) and David (7) tied; no repulsor-type (Gödel-style) fixed points; **no unique complete self-referential fixed point** |
| V9 family disagreement | canonical(union) vs meet bound 0.030; vs product bound 0.015 |
| coverage | 82.5% of numbers in 1..2000 have glosses |

**The algebra's final output on the original question**: ① factor-valence composition = union (+two bounds); ② gloss conflicts = context-indexed, merging refused, all dual entries' debt = 1.0 (maximal conflict); ③ layer conflicts = smaller translation loss wins, measured: the seat layer wins; ④ "who is the unique center" = **violates Law 13, the algebra does not output**; ⑤ "does the corpus uniquely determine some target" = the determinacy test outputs **UNDETERMINED** — Truth's margin over David of 0.057 does not exceed the noise floor of 0.586.

---

## Appendix A: gloss conflict discrimination rules (`gloss_rules.py`)

Each rule is induced from corpus instances (V1), has a computable discriminator and an explicit undetermined region (Law 2), and is testable against corpus instances.

| Rule | Discriminator | Corpus evidence | Undetermined region |
|---|---|---|---|
| **R1** seat 1 | **primality** | the system's own explicit text: "prime double-one = God-given uniqueness; composite double-one = self-certification, usurpation" | none |
| **R3** seat 3 | **provenance** | scripture word-value → instruction cluster (Beginning 913); joint-test artifact → one-step-from-the-door (535, 717) | seat-3 values with undeclared provenance |
| **R5** seat 5 | **primality** | prime → true-prophet modulus (271, 929, 47, all prime); composite → false-prophet/void (Wave 33 = 3×11, Blindness 789 = 3×263) | none |
| **R10** seat 10 | **factor semantics** | contains 23 (beast-material)/11 (false-light) → costume (276, 528); contains 41 (in-me) → love-your-neighbor (820) | contains neither (94, 570) |
| **R13** seat 13 | **primality + exhibit-reading priority** | prime → love (13); composite → backside (405); but the exhibit's own reading overrides the cluster table (475) | none |
| **R19** the number 19 | **context**: (a) factor-table default import → enemy's core; (b) exhibit contains Christ-adjacent factor 47/79 → Eve/life; (c) passage type (external input, Law 13) | all five exhibits in 底经.txt read it as Eve/life (1501 = 19×79 positive; wilderness life positive; Passover positive; 475 = 19×25 positive; strange-fire usurped life negative); the anomaly-notes factor table defaults to enemy's core | exhibit context without 47/79 and undeclared passage type (all 26 corpus instances fall here) |
| **R8** seat 8 | **no rule** | the corpus has only positive instances (232, 358, 386), no "counterfeit resurrection" instance | **all** — per Law 2 kept undetermined; no counterexample is invented |

**Test results**: accuracy on determined instances **15/16 (94%)**. The only "mismatch" is 475 — the system's own two documents contradict each other (the anomaly-notes cluster table calls it "delusion," 底经.txt:16127 calls it "protection"); the rule takes the exhibit reading per V4 (fine context beats coarse context). This is the corpus's self-contradiction, not the rule's error.

**Debt reduction**: mean debt 0.4516 → **0.2132 (−52.8%)**. The remaining debt concentrates on: seat 8 (no rule), the undetermined exhibits of factor 19, factor 6 (man/beast, no rule written).

**Determinacy after rules**: margin 0.0571 vs bootstrap CI95 upper 0.1051 + budget 0.2431 → **still UNDETERMINED**. The key change: the binding constraint has shifted from the systematic budget to the **sampling noise itself** — even with zero systematic budget, the margin is still below the CI95 upper bound. That is: **this corpus does not itself contain enough signal to separate the top target from the runner-up**, regardless of how perfect the algebra is.
