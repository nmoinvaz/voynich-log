# T1639: do the free e-run and i-run counts drift along the line?

**Verdict: undecided.** Neither class passes its positive control, so no observed D is computed, in GC2a
or IT2a. The test could not see a planted drift of +.03 often enough. This is not evidence that the run
lengths stay flat. Rule and choices: [plan.md](plan.md).

![Planted and unplanted copies of each class against its shuffle null](control.svg)

## The two classes

GC2a, deciding. D would be longer minus shorter rightwardness within twins.

| Class | Twins | D | p | Holm call (.005, then .01) | Planted pass (bar 18 of 20) | Unplanted pass (bar 1) | Result |
|---|---:|---|---|---|---:|---:|---|
| e | 12 | not computed | not computed | none | 14 | 0 | undecided |
| i | 9 | not computed | not computed | none | 5 | 0 | undecided |

D by Currier language (not deciding) is not computed either, for the same reason. So there is no sign to
report for which run length sits further right.

## Control

A copy passes with two-sided p at or below .005 from 10,000 shuffles, and a planted copy needs D above 0
([control.md](control.md)).

| Class | Planted D, target | Mean of 200 calibration copies | Mean of 20 planted copies | SD over the 20 | Null 0.5% to 99.5% | Largest D that fails, smallest that passes |
|---|---:|---:|---:|---:|---|---|
| e | +.030 | +.0300 | +.0322 | .0081 | -.0245 to +.0249 | .0269, .0271 |
| i | +.030 | +.0300 | +.0223 | .0127 | -.0282 to +.0280 | .0307, .0325 |

The last column covers planted copies only.

## What the plan got wrong

**It gave no power forecast, and the planted size is too small for this test.** To pass, a copy needs |D|
of about .027 (`e`) or .031 to .033 (`i`). A plant of +.030 is just above the first and below the second.
So about two thirds of `e` copies and under half of `i` copies could be expected to pass, against a bar of
18 in 20. The null widths that show this need no observed value, and the plan should have read them first.

**The 20 planted `i` copies average +.022, not +.030.** The move probability is set on 200 other copies.
The shortfall adds to the `i` failure but does not cause it: the pass cut is above .030.

**The pass level for one copy was a choice, and it decides `e`.** The issue does not say what p a planted
copy needs. Counts from the stored p values:

| Copy passes at | `e` planted, unplanted | `i` planted, unplanted | `e` decidable | `i` decidable |
|---|---|---|---|---|
| p at or below .005 (the plan) | 14, 0 | 5, 0 | no | no |
| p at or below .01, unadjusted (not planned) | 18, 1 | 7, 0 | yes | no |

Under the second reading `e` would be scored. It was not planned, the plan stands, and `e`'s observed D
has not been computed, so that reading has no verdict. A p between .005 and .01 passes Holm only when the
other class has p at or below .005.

## Scope

- GC2a has 12 `e` twins and 9 `i` twins ([pairs.md](pairs.md)). `aiin` is a longer form and a shorter one,
  so the plant does not move it.
- IT2a's twins were listed and nothing else was computed from them.

## Commands

From the repository root, `nice -n 10`, one process, Python 3.14 standard library. `<dl>` is the download
folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1639.py check` | 0 |
| `python3.14 -I -B scripts/t1639.py pairs <dl>` | 0 |
| `bash scripts/t1639_run.sh control <dl> <scratch>` | 0 |
| `bash scripts/t1639_run.sh score <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1639_graph.py` | 0 |

`t1639_run.sh` makes a phase under `PYTHONHASHSEED` 0 and 1 and compares them. Control and score are
byte-identical. The graph was made twice and matches. Set order reaches no output, so seeds 2 to 4 were
not run.
