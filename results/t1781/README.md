# T1781: the matched merge on 77 languages (issue #1387)

**Verdict: control-failed.** Latin with planted variants reaches G 1.3 under the matched merge in 3
of 5 seeds, and the gate needs 5. The languages and the manuscript were not scored.

## Gate

| Item | Bar | Value | Result |
|---|---|---|---|
| Deciding languages reaching 60 to 65% | at least 40 | 65 of 65 | pass |
| IT2a A and B reach the range | every seed | yes, 62.5% | pass |
| Planted Latin, G | at least 1.3 in 5 of 5 seeds | 3 of 5, 1.19 to 1.43 | fail |
| Decision rule | | not evaluated | |

| Seed | Planted G | Raw Latin G (not judged) |
|---:|---:|---:|
| 1781 | 1.4045 | 0.7795 |
| 1782 | 1.4300 | 0.7536 |
| 1783 | 1.1968 | 0.6951 |
| 1784 | 1.1921 | 0.6613 |
| 1785 | 1.3636 | 0.7008 |

## Why it failed

Post hoc, Latin only (`posthoc.md`). The T1776 row is its own gate, `results/t1776/gate.md`.

| Merge | Types merged | Planted G | Raw G |
|---|---|---|---|
| T1776: drop ends, keep the interior | all | 2.46 to 2.69 | 0.92 to 0.94 |
| Matched: drop ends, 3 classes | all | 1.22 to 1.29 | 0.47 |
| Matched: drop ends, 3 classes | s about 0.70 (planted), 62.5% removed | 1.19 to 1.43 | 0.66 to 0.78 |

The 1.3 bar was set for T1776's merge. Both merges drop the planted first letter. Turning the
interior into 3 classes then loses most of the link that the drop wins back. With every type merged
the control stays under 1.3 in all 5 seeds, so the bar sits at or above what this merge can show.
The draw of merged types moves a seed to either side of it.

## Counts

No link value went into these (`count.md`).

- 65 of 77 languages decide (at least 90% of letters `a` to `z`). All 77 reach the range.
- s is 0.69 to 0.97 for the deciding languages, 0.66 to 0.67 for the Voynich, and 0.70 to 0.71 for
  planted Latin.

## What the plan got wrong

- It took T1776's 1.3 bar over without checking that the matched merge can reach it. Reading the
  control with all types merged does not change the verdict: it fails there too.

## Commands

| Command | Exit (both runs) | Two runs identical |
|---|---:|---|
| `scripts/t1781_run.sh count` | 0 | yes |
| `scripts/t1781_run.sh gate` | 2 | yes |
| `scripts/t1781_run.sh posthoc` | 0 | yes |
| `scripts/t1781_run.sh score` | not run | |

Inputs, hashes and the amendment are in `plan.md`. The count was also run once before the
amendment; that output was not committed.
