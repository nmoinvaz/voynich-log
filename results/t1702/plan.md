# T1702 plan: recount of T1688

Issue #1306. Written and pushed before any count. No decoding: word forms and their places are
counted.

## What has been seen

T1688's `README.md` and `plan.md` (through `git show` from `origin/runs/i1291-t1688`), `results/t1669/`
and `results/t1679/` (`README.md`, `plan.md`), `results/t1639/pairs.md` and `plan.md`,
`results/t1600/plan.md`, `results/t1663/plan.md`, and the T1669, T1679 and T1688 rows of `tasks.csv`.
`results/t1663/plan.md` is one file beyond the list given to this run. It was read for the cell, null
and plant rules that the others point to. No script or JSON of T1688, T1669, T1679 or T1639 has been
opened or run. T1688's values are therefore known to the recounter; the code is not.

## Code and data

`scripts/t1702.py`, written from the rules above. Python 3.14 standard library (`-I -B`),
`nice -n 10`, one process. `dl/ivtff/ZL3b-n.txt` (`bf5b6d4a...`), `IT2a-n.txt` (`7f27a8b0...`), twin
lists from the `IT2a` tables of `results/t1639/pairs.md` (`c22b4149...`), `aiiin`/`aiin` left out.

The loader keeps the letters inside `{...}` and removes the braces.

## Deciding values

Every value the issue's hypothesis names, and the keyed 99th percentile of the deciding table.

| Id | Value (`ZL3b` unless said) | Target | Kind | Tolerance |
|---|---|---:|---|---|
| D1 | cells with keyed `V` >= 1 | 143 | count | exact |
| D2 | `x`, mean z² minus 1 with keys | 2.780 | exact expectation | .0005 |
| D3 | `x0`, the same without keys | 3.576 | exact expectation | .0005 |
| D4 | `x / x0` | .777 | ratio of D2, D3 | .0005 |
| D5 | `p`, with keys | .0001 | draw | pooled rule, n = 10,001 |
| D6 | `p0`, without keys | .0001 | draw | pooled rule, n = 10,001 |
| D7 | keyed null 99th percentile | 1.278 | draw | 4 sqrt(2) SE_q + .0005 |
| D8 | forecast copies above it, of 1,000 | 1000 | draw | pooled rule |
| D9 | control copies above it, of 20 | 20 | draw | pooled rule |
| D10 | null arm copies above it, of 20 | 0 | draw | pooled rule |
| D11 | calibration ratio, median of 200 | .805 | draw | 4 sqrt(2) SE_med + .0005 |
| D12 | `x / x0`, `e` runs | .862 | exact | .0005 |
| D13 | `x / x0`, `i` runs | .726 | exact | .0005 |
| D14 | `IT2a` `x / x0` | .774 | exact | .0005 |

* **Pooled rule:** `pbar = (hits_T + hits_own + 1) / (n_T + n_own + 2)`, `SE = sqrt(pbar(1-pbar)/n)`,
  tolerance `4 sqrt(SE_T² + SE_own²)` plus half the last printed step (half of 1/n for a count, .00005
  for p). With equal n this is about 4.5 of 1,000 (D8), 4.4 of 20 at 20 of 20 or 0 of 20 (D9, D10),
  and .0007 on p (D5, D6). If a value is away from 0 or 1 in both runs, each SE still comes from the
  pooled share.
* **SE_q (D7):** from the run's own 10,000 sorted null values, half the distance between the values at
  ranks `9900 - d` and `9900 + d`, `d = round(sqrt(10000 x .99 x .01))` = 10. Both runs take this SE.
* **SE_med (D11):** from the run's own 200 ratios, half the distance between the order statistics at
  ranks `100 - 7` and `100 + 7` (`7 = round(sqrt(200)/2)`). Both runs take this SE.
* **Gates:** D8 passes at 970 or more and D9 at 18 or more. The gate outcome and the call (supported if
  `p` < .01 and `x >= .5 x0`, with `x0` > 0 and `p0` <= .05) must follow from the recount's values.
* Draws use the target's seeds (1688, 16881 to 16884). The order of draws is this script's own, so the
  draw values need not be equal.

## Not deciding, compared in `checks.csv`

Summed `V` 704.4 and 871.8, mean z² 3.780 and 4.576, neighbor classes, cell counts per group, the other
rows of the group table, `IT2a` values, null median and largest, forecast, control and null-arm ranges,
neighbors alone and T1679's statistic. Exact values at the last printed digit. Draw values are
reported beside the target.

## Verdict

**supported** if D1 to D14 all match and the gates and the call follow. **refuted** if one fails its
tolerance; the target then stands as logged. **undecided** if a check cannot run. A mismatch caused by
a step the rule leaves unstated is judged under the reviewed code's convention, listed in
`unstated.csv`, after the blind counts are pushed.
