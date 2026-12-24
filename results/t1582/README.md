# T1582: independent recount of T720 (items 6 and 10 by hand)

## Verdict: supported

All 214 deciding rows pass, and every one of the 1,033 compared rows passes. The calls follow: item 6 is
control-failed (the pooled calibration misses its 10% check) and item 10 is shared.

| Check | T720 | Recount |
|---|---:|---:|
| Item 6 pooled peak / z | +.0529 / 7.12 | +.0529 / 7.12 |
| Item 6 planted / halfway | +.0367 / +.0313 | +.0367 / +.0313 |
| Relative error (limit 10%) | 17.3% | 17.3% |
| Half plants found, ZL3b hands 1, 2, 3 (of 20) | 6, 10, 7 | 6, 10, 7 |
| Half plants found, IT2a hands 1, 2, 3 (of 20) | 5, 6, 7 | 5, 6, 7 |
| Item 10, ZL3b hands 1, 2, 3 | .778, .822, .803 | .778, .822, .803 |
| Item 10 scaled bars, ZL3b 1A, 2B, 3B | .2662, .2487, .2325 | .2662, .2487, .2325 |
| Item 10 gate, every cell | 20 of 20 | 20 of 20 |

The equality comes from the second pass, which uses the reviewed code's conventions and seeds. It shows that T720's
values follow from its code. It is not an independent estimate of the noise in them.

## The blind pass

`blind.json` and `checks_blind.csv` were committed before any script body was read: 999 rows, 451 fail,
73 of 214 deciding rows fail. The plan and the task rows did not state enough to rebuild the values
(`unstated.csv`). The calls were already the same: the item 6 calibration failed its check (43% off), hands 1 to 3
found under 16 of 20 half plants, and item 10 was present and testable in hands 1 to 3.

The loader that reproduces T720 keeps the letters inside `{...}`. That is the committed loader, so no
logged-era reading is needed. The blind pass had deleted them.

## What ran

From `scripts/`, Python 3.14 standard library, one process, `nice -n 10`. Data: `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s t1582_blind.py ../results/t1582/blind.json` (third start; see below) | 0 |
| `python3.14 -B -s t1582_check.py ../results/t1582/blind.json ../results/t1582/checks_blind.csv` | 0 |
| `sh t1582_twice.sh <scratch>` (first run of `t1582_final.py`; second stopped from outside) | 0, none |
| `python3.14 -B -s t1582_final.py <scratch>/final2.json` (second run, restarted) | 0 |
| `python3.14 -B -s t1582_check.py ../results/t1582/final.json ../results/t1582/checks.csv` | 0 |
| `cmp <scratch>/final1.json <scratch>/final2.json` | 0 |

The first two starts of the blind pass stopped in the page bootstrap on a resample with too few words (exit 1). The
window draw and the item 10 bootstrap were fixed before any output was written. No set order feeds a draw, so no
hash-seed runs were needed.

The second run inside `t1582_twice.sh` ended during the design check with no exit line and no output, shell and
Python together. The cause is unknown. The same command was started again on its own. The two outputs are
byte-identical, and so are the two check files.

`checks_blind.csv` was written by the check script as committed with the blind pass.

## Sources read before the counts

The files listed in `plan.md`. Beyond the brief: `results/t692/plan.md` and `ORDER.md`, and the T328, T357, T358,
T389, T402, T459, T549, T668 and T796 task rows. Docstrings were printed with the brief's `awk` command for
t328, t357, t358, t389, t402, t459, t549_glance_habits, t549_report, t668, t692_common, t692_gate, t692_graph,
t692_report, t692_score, t720_ctrl10, t720_diag6, t720_gate, t720_graph, t720_lib, t720_real and t720_report.
The blind loader was adjusted to match the per-hand line and word counts in the T692 plan.

## Text slips and gaps in T720's files

- `results/t720/plan.md:80` says the half plant moves item 10 "by about a tenth". `plan.md:127` says about +.26,
  which is what the values show.
- `results/t720/plan.md:85` and the T720 task row promise a hand 2 against hand 3 B comparison for item 6. No such
  output exists and neither `score_tables.md` nor F826 says it was not run.
- `results/t720/score_tables.md:6` and `:24` give T692's call as ">= .777". The code uses .7767881. No value falls
  between the two.
- `results/t720/plan.md:50` lists the item 10 seeds but not the calibration's restore seeds (721900+i).
