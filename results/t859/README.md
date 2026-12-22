# T859: word length against context surprisal beyond frequency

**Control-failed. The Voynich was not scored: no manuscript rho_c was computed.** On 190 natural Bible stretches at the Voynich's sizes, the statistic is mostly negative (median rho_c -.090; 0 of 190 called supported against a bar of 152), so it cannot show Piantadosi's effect at 11,200 to 23,000 tokens.

Issue #462, plan `plan.md` (hash in `plan.sha256`, amended once by the coordinator before any gate result), script `scripts/t859_surprisal.py`.

## Acceptance

| item | bar | result |
|---|---|---|
| null sd printed before gates | yes | `nullsd.csv`: permutation sd .056 / .041 (A / B), interval sd .068 / .048 |
| plant-law (1,000 per cell) | >= 900 | 990, 981, 976, 981 (IT2a-A, IT2a-B, ZL3b-A, ZL3b-B) |
| plant-reverse | >= 900 | 993, 988, 980, 969 |
| scramble supported / reversed | <= 30 each | 2/4, 5/8, 1/1, 5/2 |
| refuted band reachable (200) | >= 160 | 185, 200, 194, 200 (after the calibration fix below) |
| swap exact | exact | pass in all four cells |
| python -I random hash seed, byte-identical | identical | controls part 0 and gate cell IT2a-A identical |
| **natural stretches called supported (190)** | **>= 152** | **0, FAIL** |
| permuted stretches, false supported / reversed (1,900) | <= 57 each | 4 / 4, pass |
| permuted plus reverse plant (1,000) | >= 900 | 979, pass |

Bible median rho_c -.090 beside the refuted bound +.20 (coordinator's condition): under .20, so refuted would not have been available.

## Natural controls

| size | stretches | median rho_c | min | max | rho_c > 0 | called reversed (p_neg <= .0025) |
|---|---:|---:|---:|---:|---:|---:|
| A (11,200 tokens) | 95 | -.106 | -.338 | .104 | 9 | 29 |
| B (23,000 tokens) | 95 | -.072 | -.233 | .091 | 22 | 19 |

Language means run from -.18 (Spanish) to 0 (Albanian); none is above 0. `control.svg` plots every stretch. The permuted controls pass, so the negative values are in the real pairing of length with context surprisal in natural text under this estimator, not a bias of the statistic.

## What this means

- The positive control is the gate for the test's purpose: it asks whether natural text shows the effect at this size with this estimator. It does not. The Voynich was therefore not scored, as the plan says.
- Piantadosi (2011) used n-gram models from corpora of millions of tokens. At 11,200 to 23,000 tokens, with the token's own pair left out and the unigram as prior, mean surprisal of a type is dominated by estimation noise and by how often its contexts repeat, and the partial correlation comes out negative.
- Beside rows (Timm, Naibbe, last-glyph context) were not run, since `score` refuses.

## Deviations, in order

1. After the null sd print, the p of the supported call moved from the token bootstrap to the permutation null, and the refuted bound from +.05 to +.20 (`plan.md`, first table). The coordinator accepted the permutation p and added the Bible-median condition (Amendment 1).
2. The first refuted-band gate failed in all four cells with m = 1.0. Cause: `calibrate` chose its direction from the sign of the target, and the target 0 took the wrong branch, so the plant ran at full strength. Fixed to use the plant's sign, then only the refuted gate was rerun (first result kept in `logs/gates_first_merge.csv` and `logs/ref_first/`). The law, reverse and scramble gates and the controls do not use a zero target and were not rerun; the controls ran on the earlier file and give the same results for their negative target.

## Files

`nullsd.csv`, `gates_*.csv`, `gates.csv`, `controls_part*.csv`, `controls.csv`, `determinism.csv`, `control.svg`, `logs/`.
