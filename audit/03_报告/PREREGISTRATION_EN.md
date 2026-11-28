# Base Scripture Valence-Algebra Experiment — Pre-registration

Date: 2026-11-28 ｜ Data: 516 clean gematria exhibits extracted from 底经.txt (33 phrase-value artifacts removed) ｜ Code: `gloss_vocab.py` + `analyze_center.py`

## Hypotheses

- **H1 (the system's claim)**: in the glossed semantic space of the Base Scripture corpus, the **unique center** of the exhibit-word distribution (centroid / medoid / attractor) is the **Christ vector** (Jesus 386 / Messiah 358 / Christ-factor 47).
- **H0 (rival)**: the unique center is a different standard vector — candidates: David 14 (the modulus origin), Torah 611, Israel 541, Yahweh 26, Truth 441 — or there is no unique center (multiple attractors).

## Pre-registered criteria (fixed before any analysis code ran)

- **C1 Uniqueness**: the dynamics must converge to a single attractor; multiple attractors ⇒ H1 fails.
- **C2 Center identity**: the nearest standard vector to both the centroid and the medoid must be Christ (386/358/47, any of them), with a cosine margin over the runner-up > 0.05.
- **C3 Algebra robustness**: the conclusion must hold in the same direction under **all three algebra variants** (A weakest-link / B weighted-sum / C sign-preserving product). If the center identity flips between variants ⇒ the result is algebra-dependent ⇒ H1 is not supported.
- **C4 Permutation test**: randomly permute the SEAT/FACTOR gloss→valence mapping 1000 times and recompute the center-identity distribution. If "Christ as center" is not significant under the permutation null (p > 0.05, i.e. the real-gloss result falls within the common range of random reassignments) ⇒ the center is determined by geometry/encoding, not by the gloss structure ⇒ H1 fails.
- **C5 Hostile encoding control**: deliberately invert the dual-gloss weights (hostile variant); if the center flips to Torah/Israel/David ⇒ the result depends on encoding weights ⇒ H1 fails.

## Falsification conditions (what counts as failure, written down in advance)

If any of the above criteria fails, report "the data do not support 'the Torah points to Christ' as the unique center," and report who the actual center is.

This pre-registration was written to disk before any analysis code was run.
