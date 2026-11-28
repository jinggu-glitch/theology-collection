# Definition and Verdict on the Three Undefined Rules

Date: 2026-11-28 ｜ Basis: `rule_candidates.py` full-method test + division-source verification

---

## 1. The problem

The corpus uses modified word-values in three exhibits without defining the modification's operation:

| Line | Context | Corpus usage | Word's standard value |
|---|---|---|---|
| L12496 | 1839 = 167 × 11 + 2 | 167 = Passover's (פסח) **expanded value** | 148 |
| L12844 | 258 = 6 × 43 | 43 = David's (דוד) **compressed** value | 14 |
| L253 | 1501 = 19 × 79 | 79 = the crucified Yeshua's **reduced** value | 386 / 397 |

## 2. Candidate test: no standard operation reproduces them

Nine standard gematria operations tested per word:

| Word | Target | standard | milui | milui-alt | AtBash | Albam | AchasBeta | ordinal | letter-name initials |
|---|---|---|---|---|---|---|---|---|---|
| פסח | 167 | 148 | 619 | 609 | 97 | 98 | 169 | 40 | 148 |
| דוד | 43 | 14 | 880 | 880 | 290 | 170 | 17 | 14 | 14 |
| ישוע | 79 | 386 | 522 | 522 | 161 | 283 | 507 | 53 | 386 |
| יהושוע | 79 | 397 | 540 | 540 | 341 | 413 | 520 | 64 | 397 |

Numeric operations on the standard value (digital root, digit sum, digit product, mod 42/49/14/7, square root, ÷4, ÷5) likewise all missed (the only coincidence: יהושוע ÷ 5 floor = 79, see §5).

**Conclusion 1: these three numbers are not computed from the words.** None of the traditional Jewish gematria expansion/reduction operations (milui, atbash, albam, achas beta, ordinal, digital root) produces the target values.

## 3. Division-source verification: all three numbers are exactly the division results in the corpus's decompositions

| Corpus decomposition | Division re-computation | Value used by the corpus |
|---|---|---|
| 1839 = 167 × 11 + 2 | (1839 − 2) ÷ 11 = **167** | 167 |
| 258 = 6 × 43 | 258 ÷ 6 = **43** | 43 |
| 1501 = 19 × 79 | 1501 ÷ 19 = **79** | 79 |

All three match exactly. **Conclusion 2: the true source of these three numbers is division, not the word.** The corpus's actual procedure is:

1. Take the total N;
2. Choose a divisor a with a theological gloss (11 = Immanuel's letter count; 6 = man/sixth day; 19 = Eve/life);
3. Compute b = (N − remainder) ÷ a;
4. Attach b to a word W needed by the theology, using the "expanded/compressed/reduced" modifier to paper over the gap between W's true value and b.

Reverse verification (if the words' true values were used, the decompositions all fail): 1839÷148 = 12.42; 258÷14 = 18.43; 1501÷386 = 3.89. The corpus needed 167/43/79 because it **first** wanted the theological pairings "Passover × Immanuel," "man × David," "Eve × crucified Yeshua," and then found numbers to fill them.

## 4. Definition (honest version)

By measured source, the only definition of the three "rules" is:

> **Expanded/compressed/reduced value (W, N, a) ≡ (N − c) ÷ a**, where N is the total being decomposed, a is the glossed divisor, c is the remainder.
> The value is determined by the decomposition context and is unrelated to W itself.

This definition is computable and unambiguous — it is exactly what the corpus actually executes. But its consequence must be recorded alongside:

> **Under this definition, the decomposition result carries no information about W.** Numbers do not flow from word to decomposition (word → value → decomposition); they flow from decomposition to label (division result → word-name attached). Theology chooses W and a; arithmetic only supplies b = N÷a as filler.

In the language of the valence algebra V: this is a failure case of V5 (context-indexed glosses) — the modifier is a **pseudo-context**: it claims the value comes from some transformation of the word, when the actual value comes from division. The correct handling is to record it per V5 as **conflict debt**: the difference between W's standard value and the value the decomposition demands (167−148 = 19; 43−14 = 29; 79−386 = −307), booked per exhibit, never merged.

## 5. Two coincidences (must be recorded, to prevent their use as rules)

- **יהושוע ÷ 5 = 79** (397 ÷ 5 = 79.4, floored to 79). If someone wants to define "reduction = ÷5 floor": פסח ÷ 5 = 29 ≠ 167, דוד ÷ 5 = 2 ≠ 43. The rule fails for the other two cases, and the choice of 5 has no source — it is a coincidence, not a rule.
- **ישוע mod 49 = 43** (386 − 343 = 43), exactly the "compressed David" value. This arithmetic relation between 386 and 43 is a chance product of the system's 49 (ruler) modulus, unrelated to דוד (14).

Only one use of the two coincidences is legitimate: they demonstrate **why modifier rules are dangerous** — with a large enough operation library (÷5, mod 49, milui, atbash …), any target value can be hit by some operation. Rules must be defined before running and applicable to all instances; they cannot be selected after the instance. All three of these modifiers were selected after the instance.

## 6. Constructive alternatives (if the system needs real rules)

The system can adopt the following **pre-defined, universally applicable** expansion/reduction operations and accept the values they give:

| Rule | Definition | פסח | דוד | ישוע |
|---|---|---|---|---|
| R-milui | each letter counted by its name's value | 619 | 880 | 522 |
| R-atbash | letters substituted אתבש then summed | 97 | 290 | 161 |
| R-ordinal | sum of letter positions | 40 | 14 | 53 |
| R-dr | digital root | 4 | 5 | 8 |
| R-digit-sum | digit sum of the standard value | 13 | 5 | 17 |

None of these rules gives the corpus's 167/43/79 — but every one of them is **reproducible, unambiguous, universally applicable**. Adopting any one of them, the three exhibits using modifiers (L12496, L12844, L253) must be recomputed per the new rule, and their theological readings will most likely die with the old numbers. That is the cost of defining rules, and also the value of defining them.

## 7. Verdict

1. **"Expanded value," "compressed," and "reduced" are not rules**; they are theological labels on division results. The honest definition (b = (N−c)÷a) has been given in §4, and its information content recorded as zero.
2. The three exhibits (L12496, L12844, L253) are booked as conflict debt per V5 and may not be cited as evidence.
3. If the system needs real rules, adopt one from §6 and recompute all affected exhibits.
4. The two coincidences in §5 are registered as **prohibitions**: operations must be defined before the instance; selecting after the instance is overfitting, isomorphic with the system's own General Rule #1 (manufacturing revelation).
