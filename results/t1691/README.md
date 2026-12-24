# T1691: are neighboring paragraphs' twin leans more alike than distant ones?

**Verdict: control-failed.** The planted drift reached p below .01 in 677 of 1,000 copies in `IT2a`,
under the bar of 970. The positive control was not run and no paragraph was scored, so the manuscript
says nothing here about a drift or a reset.

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies with p below .01 | 677 of 1,000 | at least 970 | **no** |
| Positive control: planted copies with p below .01 | not run | at least 18 of 20 | - |
| p of neighbor minus distant mean product | not computed | < .01 supported, > .05 refuted | - |

## Forecast (`GC2a` not deciding)

| Value | `IT2a` | `GC2a` |
|---|---:|---:|
| Planted copies with p below .01, of 1,000 | 677 | 429 |
| Planted copies with p below .05, of 1,000 | 859 | 657 |
| Median p | .0030 | .0172 |
| Largest p | .601 | .918 |
| Median statistic | .405 | .370 |
| Lowest statistic | -.128 | -.477 |

The unplanted null arm was not run either: it runs beside the control, which the failed forecast
stops.

## What the test had to work with

| Count | `IT2a` | `GC2a` |
|---|---:|---:|
| Scored pages | 31 | 31 |
| Scored paragraphs | 163 | 195 |
| Neighbor pairs | 91 | 128 |
| Distant pairs | 356 | 572 |
| Twin tokens in scored paragraphs | 5,357 | 5,490 |

All 31 pages are Currier B, in both files. A Currier A report was never possible.

## Why the power is low

This is an explanation after the fact, and no run tests it. Holding each page's own lean removes what a
drift gives all of a page's paragraphs in common. With about 5 scored paragraphs on a page, what is left
differs little between neighbor and distant pairs.

## Limits

* The result is about this test's power, not about the manuscript. A drift of the planted size would be
  missed about one time in three in `IT2a`.
* It does not change T1678: the paragraphs of a page lean differently.

## Open steps the plan filled

* The paragraph score uses T1678's cells, so a pair with `V` under .5 in a paragraph adds nothing. A
  score over every pair's tokens is the other reading. Neither it nor its forecast was computed.
* Distance counts unscored paragraphs, so scored paragraphs 1 and 3 are not neighbors.
* The plant's SD of .6 is the noise's. The log-odds then has SD .84.
* "The drift's left forms" are `sh`, `qo` and `k`. The sign does not change the statistic.

## Where the task or the plan was wrong

* The branch is based on `runs/i1281-t1678`, not `origin/main` as the issue says, on the coordinator's
  instruction.
* The coordinator's steps put the positive control first. The issue's rule puts the forecast before it
  and stops on a failure. The plan follows the issue.

No step of the plan had to change.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.10, standard library, `nice -n 10` (Windows below-normal priority), one process.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python -B -s scripts/t1691.py check` (self-test) | 71aa1afe | 0 |
| `bash scripts/t1691_phase.sh cells DL` | bcba1a86 | 0, 0 |
| `bash scripts/t1691_phase.sh forecast DL` | b09e6137 | 0, 0 |
| `bash scripts/t1691_repeat.sh DL <scratch>` | this one | 0 |

`control` and `score` were not run. The repeat made the 4 JSON files again under `PYTHONHASHSEED=1`,
after a first run under 0. All were byte-identical. See [repeat.log](repeat.log).

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: scored paragraphs, their tokens and V, and the neighbor and distant pair lists.
* `forecast_*.json`: the power gate.
* `repeat.log`: the repeat's exit codes and comparisons.
