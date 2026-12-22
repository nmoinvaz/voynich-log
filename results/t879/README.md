# T879: what carries the positive neighbor link?

**V1 control-failed, V2 undecided, V3 supported.** Holding the junction fixed (arm J) removes 21 to 45% of T865's delta, and three of four cells stay above half of it; IT2a-A sits at the bar (+.0200 against h +.0182, p_pos .0049, over the .0025 line). The link also reaches lags 2 to 5 in all four cells (pooled +.031 to +.036, upper bounds +.042 to +.051). The near-relatives arm failed a gate on IT2a-A before scoring, so whether near relatives account for the reversal is not answered.

Issue #482, plan `plan.md` (hash in `plan.sha256`), script `scripts/t879_decomp.py`, graph `scripts/t879_graph.py`.

![delta by cell](decomposition.svg)

## Scores

h = half of T865's filed delta. An arm "accounts" if d is at or below h with p_pos over .0025, "remains" if d is over h with p_pos at or under .0025. The p floor is 1/10,001.

| cell | T865 delta | h | arm J d | p_pos | arm J call | lags 2 to 5 d | upper 97.5% | L call |
|---|---:|---:|---:|---:|---|---:|---:|---|
| ZL3b-A | +.0432 | +.0216 | +.0287 | .0002 | remains | +.0359 | +.0513 | reaches |
| ZL3b-B | +.0506 | +.0253 | +.0399 | .0001 | remains | +.0335 | +.0423 | reaches |
| IT2a-A | +.0365 | +.0182 | +.0200 | .0049 | undecided | +.0346 | +.0513 | reaches |
| IT2a-B | +.0590 | +.0295 | +.0468 | .0001 | remains | +.0315 | +.0417 | reaches |

Arm N has no scores: all four cells are control-failed (see Acceptance).

- Arm J keeps 55 to 79% of the T865 delta (ZL3b-A 66%, ZL3b-B 79%, IT2a-A 55%, IT2a-B 79%). The class of first and last glyph therefore explains part of the link but not most of it.
- In IT2a-A the call is undecided, not remains: d is over h by .0018, inside the null's reach at the .0025 line. This is the only cell that is not clear.
- Lags 2 to 5 pool 23,000 to 58,000 pairs per cell. The pooled delta is as large as the lag-1 delta of T865 in ZL3b-A (+.036 against +.043) and IT2a-A (+.035 against +.037), and smaller in the B cells.

## Acceptance

| item | bar | result |
|---|---|---|
| null sds printed before gates | yes | `nullsd.csv` |
| arm N near plant accounts (1,000) | >= 900 | **884 on IT2a-A, FAIL**; 988, 938, 992 elsewhere |
| arm N natural-side plant negative | >= 900 | 927 to 999 |
| arm N generic plant remains | >= 900 | 1,000 in all four |
| arm N near plant leaves J remains | >= 800 | 882 to 975 |
| arm N scramble false remains | <= 30 | 0 to 7 |
| arm J junction plant accounts (500) | >= 450 | 496 to 500 |
| arm J natural-side plant negative | >= 450 | 500 in all four |
| arm J generic plant remains | >= 450 | 497 to 500 |
| arm J junction plant leaves N remains | >= 400 | 499 or 500 |
| arm J scramble false remains | <= 15 | 0 or 1 |
| arm J analytic expectation vs 200 draws | abs z <= 3.5 | max 1.42 to 2.27 |
| arm L window-6 plant reaches | >= 900 | 964 to 984 |
| arm L window-2 plant confined | >= 800 (amended, see Deviations) | 871, 881, 997, 997 |
| arm L scramble false reaches | <= 30 | 0 |
| arm L confined reachable (200) | >= 160 | 177 to 200 |
| swap exact (every plant) | exact | pass |
| Bible natural stretches negative, arm N (190) | >= 152 | 183 |
| Bible natural stretches negative, arm J (190) | >= 133 | 161 |
| shuffled false remains or reaches (1,900) | <= 57 each | N 5, J 0, L 0 |
| python -I random hash seed byte-identical | identical | gate IT2a-A L, controls part 0 |

92 gate rows, 1 failed. A failed gate ends that arm as control-failed (coordinator ruling, no bar changes after the plan was frozen), so V1 is control-failed and arms J and L were scored.

The 7 natural stretches not negative under arm N are Finnish (6) and German (1). Under arm J the 29 are spread over 10 languages (Finnish 8, Hungarian 5, German 4).

## Beside, no verdict

| variant | ZL3b-A | ZL3b-B | IT2a-A | IT2a-B |
|---|---:|---:|---:|---:|
| lag 2 | +.037 | +.035 | +.040 | +.038 |
| lag 3 | +.033 | +.023 | +.023 | +.020 |
| lag 4 | +.040 | +.039 | +.052 | +.037 |
| lag 5 | +.033 | +.040 | +.020 | +.031 |
| near pairs dropped and junction held (N+J) | +.028 | +.037 | +.020 | +.044 |

- The link does not fade with lag: lags 2 to 5 run +.020 to +.052 with no trend. Lag 3 is the lowest in three cells and lag 5 in IT2a-A (p_pos .095).
- Dropping near pairs on top of the junction (N+J) leaves delta within .0009 to .0033 of arm J in the three clear cells. That row comes from the control-failed arm N, so it is not evidence.
- Bible stretches: natural arm J median -.043 (range -.136 to +.032), lags 2 to 5 median +.006 (range -.029 to +.058). Three of 190 stretches reach +.0315, the smallest Voynich pooled value; they are two Lithuanian and one Finnish stretch, so a positive long-lag link is not absent from natural text, only rare.
- Timm's 20 texts: arm J median -.002, lags 2 to 5 median +.015 (range +.008 to +.040, two at or over +.0315). The Naibbe ciphertext is -.006 (arm N), -.011 (arm J) and -.004 (lags 2 to 5).

## What this does and does not say

- The reversal is not carried by the first and last glyph of each word alone: in three cells arm J still leaves more than half of it.
- It is not confined to adjacent words. A frequent word tends to have frequent words within five positions, not only next to it. That fits a page-local or line-local preference for frequent types, or reuse of material within a line, more than a link that is created at word junctions.
- It does not say what the link is. The arms test adjacent near pairs only, not a 10-word window of near relatives, and V1 and V2 are not exclusive: near relatives share first and last glyphs, so part of what arm J removes is arm N's share.
- The pseudo-pages for Bible and Timm are 400 words, a different unit from folios.

## Deviations

1. The window-2 confined gate bar is 800 of 1,000, not the issue's 900, amended before any gate file or arm statistic from a plants-only trial. At A-cell size even a scramble is called confined in only 177 to 183 of 200 copies (about 88%), so 900 contradicted the issue's own 160-of-200 reachability bar. Accepted by the coordinator.
2. Arm J's natural-side plant re-deals tokens inside each (page, first glyph, last glyph) class by alternation, at full = the filed delta, instead of a plain junction swap. The junction source alone caps near +.07 in the B cells (the class explains that share of the variance), so a source-only plant could not reach the natural side there.
3. Arm J's null does not hold paragraph-first status, unlike T829 (stated in the issue).
4. The commit message of the gates commit (66dd6793) says "the other 71 gate rows"; the count is 91.

## Pitfalls

- The arm J source plant must be class-level. A swap-based junction plant put most of its link into near pairs, so arm N removed it too, and it could not reach the target in the B cells.
- `python -I` ignores `PYTHONHASHSEED`, so every set is iterated sorted.

## Files

`reader.csv`, `nullsd.csv`, `gates_*.csv`, `gates.csv`, `controls_part*.csv`, `controls_stretches.csv`, `controls.csv`, `determinism.csv`, `scores.csv`, `beside.csv`, `decomposition.svg`, `logs/`.
