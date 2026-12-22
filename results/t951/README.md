# T951: do Voynich word types form word classes? (#554)

**Refuted by the filed rule.** In Currier B, types that keep like company on their left do not keep like company on their right, among types with different edge units. z is -0.24 in ZL3b and 0.32 in IT2a. All 12 gate rows passed.

| Reading | Tokens | Lines | N | Shuffle mean | z |
|---|---|---|---|---|---|
| ZL3b B | 23002 | 2466 | .00861 | .00930 | -0.24 |
| IT2a B | 22797 | 2466 | .01017 | .00911 | 0.32 |

## Gate, committed before the manuscript's z

| Row | n | z >= 3 | z < 2 | Needs z >= 3 in |
|---|---|---|---|---|
| Natural text (19 Bibles x 5) | 95 | 77 | 15 | at least 67 |
| Timm | 20 | 0 | 20 | at most 2 |
| Junction, ZL3b / IT2a | 20 / 20 | 0 / 0 | 20 / 18 | at most 2 |
| Preferred place | 20 / 20 | 0 / 0 | 19 / 19 | at most 2 |
| Length tie (excess .148 / .142) | 20 / 20 | 0 / 1 | 17 / 19 | at most 2 |
| Same gallows (ratio 1.21 / 1.21) | 20 / 20 | 0 / 1 | 20 / 18 | at most 2 |
| 8 planted classes | 20 / 20 | 18 / 20 | 0 / 0 | at least 16 |

## Beside, no verdict

| Row | z >= 3 | Median z |
|---|---|---|
| Currier A, ZL3b and IT2a | 0 of 2 | 0.5, -0.2 |
| Currier A, run units | 0 of 2 | 0.6, -0.3 |
| Currier B, run units | 0 of 2 | -0.2, 0.4 |
| Naibbe | 2 of 2 | 5.3, 6.7 |
| Homophone word codes, flat | 19 of 19 | 16.6 |
| Homophone word codes, 6:3:1 | 17 of 19 | 16.8 |
| Timm, own lines | 0 of 20 | -0.6 |

## How to read it

- 15 of the 95 natural stretches also score below 2. A refutation is therefore weak against language: about 1 natural stretch in 6 shows no classes by this test.
- The manuscript sits low even for natural text. Only 5 and 6 of the 95 stretches score at or below its two values.
- A word code with up to three spellings per word keeps the classes. This result does not speak to codes that split words much further.

## Outside the rule

`scripts/t951_explore.py`, run after the verdict, drops the demand that alike types differ in first and last unit. It changes nothing above.

| Unrestricted form | z >= 3 | z range | Median N |
|---|---|---|---|
| Manuscript ZL3b / IT2a | yes / yes | 5.2 / 4.8 | .0248 / .0253 |
| Junction plants ZL3b | 2 of 20 | -1.3 to 3.4 | .0136 |
| Junction plants IT2a | 4 of 20 | -0.7 to 4.2 | .0173 |
| 8 planted classes | 40 of 40 | 3.4 to 20.6 | .0421 / .0392 |
| Natural text | 90 of 95 | 0.1 to 37.8 | .0682 |

So the manuscript does show some shared company, but only once types sharing an edge unit are let in. The junction plants are weaker than the manuscript here. This run cannot say whether a stronger junction rule, copying or classes that share edge units makes the difference.

## Choices and departures

- The filed statistic says the differences are "scaled to unit vectors". The pilot first divided each by sqrt(expected + .5), and the plan kept that; the coordinator confirmed it. The form without the division is `z_literal`: -1.66 and -1.40 on the manuscript. It fails the planted-class row (2 of 20 and 0 of 20) and the natural row (54 of 95), so it has no power there.
- Natural text uses the `t884_reader` markup reading. The pilot used the older reader. The gate counts match the pilot's within a few.
- Manuscript plants were built and gated for each reading separately.
- Naibbe gives 2 stretches of this size. The pilot cut 3, allowing pieces down to 90% of it.
- After the gate commit, `t951_run.py` gained a `strict` switch and a main guard for the exploratory script. The reruns below use the final script and match the committed gate.

## Files

`plan.md` and `plan.sha256` (before any run), `gate.csv`, `gate_summary.csv`, `calib.csv`, `results.csv`, `verdict.txt`, `beside.csv`, `explore.csv`. Run `scripts/t951_run.py DL REPO results/t951 gate|score|beside`, then `scripts/t951_explore.py DL results/t951`.
