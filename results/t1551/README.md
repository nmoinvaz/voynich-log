# T1551 (issue #1154): recount of T287, the retuned near-the-pen scribe

## Verdict

**Supported under the reviewed code's conventions. Not reproduced from the published text alone.**

Two readings were run, both from `plan.md` (committed before any check):

| Reading | Search picks | Test S79 misses | Drift bars held (style / rise / curve) | Call |
|---|---|---|---|---|
| Blind (rebuilt from `results/t287.md` and the T286 and T280 reports; `run1`, repeat `run2`) | trial 32, S79 misses 8 plus a curve miss | 9 / 9 / 9 (mean 9) | 1/3, 1/3, 0/3 | not supported |
| Fitted (reviewed T287 and T286 code read after the blind counts were pushed; `run3`, repeat `run4`) | trial 36, S79 misses 4, no drift miss | 5 / 5 / 5 (mean 5.0) | 3/3, 3/3, 2/3 | partial |
| Published | trial 36, S79 misses 4, no drift miss | 5 / 5 / 5 (mean 5.0) | 3/3, 3/3, 2/3 | partial |

The blind reading fails R1, R3 (style, D(384), D(6144)), R4, R5 and R6 of the plan. The rows are in `checks.csv` with the published line and my file for each failing case.
The fitted reading passes every deciding row, and its chosen setting equals the published trial 36 to every digit.
By the issue's rule the blind reading is a refutation. The cause is two unstated steps (below), so the verdict across both readings is the coordinator's to rule.

## What is unstated

Full table in `unstated.csv`. Two steps decide the result; the rest do nothing.

| Step | Report says | Blind choice | Reviewed code | Effect |
|---|---|---|---|---|
| Search stream | seed 1, 40 trials | `Random(20261220)`, `varier(base)` every trial | `Random(20261222)`, `varier` on the best trial so far | decides the chosen setting (trial 32 vs 36) |
| Copy offset | L 60 words back, geometric | geometric draw, redraw past the page start | `int(expovariate(1/L))`, clipped to the page start | decides the test rows: the published settings give page style 3.83 and rise +0.12 blind, 5.63 and +0.24 reviewed |
| Ranking tie-break | summed distance | `F2.note` distance | adds page style, rise and three curve distances | not isolated; run3 used the reviewed rule |
| Null shuffles in the test | not stated | 30 | 8 | none: rows identical at 8 and 30 |
| Previous page | previous page with v 0.8 | uniform over its words | same | none |
| Hash order | not stated | `PYTHONHASHSEED=0`, test at 1-4 | not handled | none, see below |

Blind check that the search procedure is unstated: none of the stream seeds 20261220, 20261222 or 1, applied as one `varier(base)` per trial, reproduces the published best settings in 40 trials. The published values lie outside one `varier` step from base (ratios 1.46 for two edits, 1.58 for line-end mark, 1.87 for run copy, 3.15 for split), so the walk compounds.

Attribution runs on the published settings, test seeds 21-23 (`attr_*`):

| Copy offset | Null shuffles | Page style | Rise | S79 misses | Drift bars held |
|---|---|---|---|---|---|
| geometric, redraw (blind) | 8 | 3.92 / 3.41 / 4.14 | +.13 / +.09 / +.13 | 5 / 4 / 6 | 0/3, 0/3, 0/3 |
| geometric, redraw (blind) | 30 | same as above (`run1/test_published`) | | | |
| exponential, clipped (reviewed) | 30 | 5.45 / 5.58 / 5.86 | +.21 / +.27 / +.25 | 5 / 5 / 5 | 3/3, 3/3, 2/3 |
| exponential, clipped (reviewed) | 8 | same as above (`run3/test_chosen`) | | | |

## Deciding rows (fitted reading, tolerance 4 SE plus half the last digit)

| Row | Published | Mine | Tolerance | Pass |
|---|---|---|---|---|
| R0 Voynich B row and control | 5.71 / 96% / +0.25, control PASS | identical digits, PASS | exact | yes |
| R1 chosen setting | trial 36 | trial 36, all 11 values equal | exact | yes |
| R2 best trial at seed 1 | S79 4, drift 0 | 4, 0 | 3.3 | yes |
| R3 page style | 5.63 | 5.63 | 0.68 | yes |
| R3 rise | +0.243 | +0.244 | 0.105 | yes |
| R3 D(24) / D(384) / D(6144) | 1.063 / 1.510 / 1.753 | 1.064 / 1.511 / 1.755 | 0.07 / 0.18 / 0.22 | yes |
| R4 mean S79 misses | 5.0 | 5.0 | 0.05 | yes |
| R5 drift bars | 3/3, 3/3, 2/3 | 3/3, 3/3, 2/3 | same outcome | yes |
| R6 call | partial | partial | | yes |

Per-seed test rows match the published ones to the printed digit.

## How independent

- The blind pass was written from `results/t287.md`, the T286 and T280 reports and their task and finding rows only. It was run and pushed (`c2cd6f4b`) before `t287_retune.py` or `t286_near_pen.py` was opened. Those two files were opened in full after that push, and the fitted reading is explicitly fitted, not independent confirmation.
- Shared S79 code imported unchanged: `fabriquer`, `fabriquer2`, `batterie` (research checkout), `mx`, `t275_scalefree.SEPS`, `t280_s79_pages.row`. `fabriquer3` is not imported; the reviewed T287 imports it and restores `fabriquer.retoucher`.
- T287 imports `mx`, `t280_s79_pages`, `t286_near_pen`, `fabriquer`, `fabriquer2` and `fabriquer3`. None of them is on my exposure list by name (t184_192, t156_161, t162_169, t051_uniformity, t044, T110/T116, T421d, T055, T074, T1131, compare8). `t280_s79_pages` imports `t255_e_habit` and `t275_scalefree`, which I had read (`over_all` and `dcurve`), as the plan states.
- `fab()` in `scripts/t1551_recount.py` is my own copy of the S79 loop with the near-the-pen change. Python 3.10.0, standard library only.

## Repeats

| Check | Result |
|---|---|
| Blind `run2` vs `run1` | every output file byte-identical (stdout header differs: two new convention keys were added to its print) |
| Fitted `run4` vs `run3` | every output file and stdout byte-identical |
| Hash seeds 1-4, test stage, fitted (`run3_hs*`) and blind (`run1_hs*`) | rows and S79 miss lists identical to seed 0; `test_*.json` differ only in `sens_ordre_des_mots_ecart` (3rd decimal), a value that sets the miss only if it crosses its interval and does not here |
| Exit codes | all 0 |

## Time

One trial is about 46 s: 7.8 s to fabricate and take the 13 S79 measures, 38 s for page style and curve. The 40-trial search is 28-31 min, and a full run with the test stage about 45 min on this laptop at below-normal priority. No run came near 2 h.

## Files

```
scripts/t1551_recount.py   rebuild: fabricator, search, test (modes ref stream time search test sens)
scripts/t1551_compare.py   compares a run with results/t287.md, writes checks.csv
scripts/t1551_drive.sh     queue used for run3, run4, run2 and the hash-seed tests
scripts/t1551_attrib.sh    published settings, one convention at a time
results/t1551/plan.md      frozen before any check
results/t1551/checks.csv   every row, both readings, with published line and my file
results/t1551/unstated.csv unstated steps
results/t1551/run1, run2   blind pass and repeat
results/t1551/run3, run4   fitted pass and repeat
results/t1551/*_hs1..4     hash-seed tests
results/t1551/attr_*       convention attribution
```

Run (`PYTHONHASHSEED=0 python3 -B scripts/t1551_recount.py ../../voynich-research ../../voynich-log/dl results/t1551/run3 all --set edge=expo --set greedy=1 --set rank=full --set stream=20261222 --set nmel_test=8`).

## Recommended follow-up

- Add the stream seed, the greedy walk and the copy-offset formula to the T287 and T286 reports.
- Treat the copy-offset form as a fitted detail in any later near-the-pen task: swapping it for a geometric draw moves page style by 1.8 on the published settings.
