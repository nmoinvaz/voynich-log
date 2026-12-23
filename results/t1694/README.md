# T1694: does the hand repeat the stroke count it made in the previous word?

**Verdict: control-failed.** The design cannot see the excess the rule asks for. Copies of `IT2a`
with a planted excess of .04 pass 804 of 1,000 times, and 970 were needed. No form of the manuscript
was read against its predecessor, so this says nothing about the hand.

Issue #1297. Method: [plan.md](plan.md), pushed before any value it judges.

## Deciding values

| File | Gate | Value | Bar | Verdict |
|---|---|---:|---:|---|
| `IT2a` (decides) | forecast, copies with p < .01 | 804 / 1,000 | 970 | **fails** |
| `IT2a` | expected excess that would pass 970 | .0502 | .04 planted | - |
| `IT2a` | positive control | not run | 18 / 20 | stopped |
| `IT2a` | unplanted null arm | not run | not deciding | stopped |
| `IT2a` | score | not run | p < .01 | stopped |
| `GC2a` (exploratory) | forecast | 720 / 1,000 | 970 | fails |
| `GC2a` | expected excess that would pass 970 | .0574 | .04 planted | - |

The issue's rule stops the task at a failed forecast, so the 20-copy control and its null arm were not
run. `e` and `i` apart, the Currier languages and the other-stroke comparison are parts of the score,
so none was computed.

## Why the power is short

| Count | `IT2a` | `GC2a` |
|---|---:|---:|
| Units | 1,967 | 1,758 |
| Units after a long run | 772 | 689 |
| Strata (page x class x twin x third) | 1,201 | 1,067 |
| Strata where a permutation can move a form | 120 | 115 |
| Units in those | 500 | 448 |

Only a quarter of the units sit in strata where the two predecessor classes and both forms meet. The
rest cannot move under a permutation, yet they count in the denominator of the excess. So .04 over all
units is a large effect in the units that can carry it: the planted copies multiply the odds of the
longer form after a long run by 1.79 (`t` = .579), which at even odds is 50% against 64%. Even that
passes only 8 times in 10.

## After the failure, not deciding

[sensitivity.json](sensitivity.json) repeats the forecast from margins alone under two other designs.
It was written after the forecast failed. No form is read against its predecessor in it.

| Design | `IT2a` passes | `IT2a` excess for 970 | `GC2a` passes | `GC2a` excess for 970 |
|---|---:|---:|---:|---:|
| As planned | 804 | .0502 | 720 | .0574 |
| Literal word-type rule (`p` differs from `w`) | 803 | .0523 | 713 | .0572 |
| No position third (page x class x twin) | 625 | .0633 | 511 | .0693 |

* The verdict does not depend on the plan's reading of "a different word type".
* Dropping the position third does not rescue the design. More units can vary (923 in `IT2a`), but
  the excess is still taken over all units. The same .04 is then spread over more strata, each adding
  noise, and power falls.

## The rule's wording

The issue asks for a previous word "of a different word type". Read literally, the rule drops a unit
only when the previous word is the same form as the current one, so who is dropped depends on the form
that is then permuted. That biases the excess below 0. The plan excludes both sides of the current
twin instead (1,967 units in `IT2a` against 2,027). A redesign should keep that wording.

## Commands

Python 3.10, standard library, one process at below-normal priority. `<dl>` is the data folder.

| Command | Exit |
|---|---:|
| `python -B -s scripts/t1694_run.py check` | 0 |
| `python -B -s scripts/t1694_run.py counts <dl>` | 0 |
| `python -B -s scripts/t1694_run.py forecast <dl>` | 0 |
| `python -B -s scripts/t1694_sensitivity.py <dl>` | 0 |
| `bash scripts/t1694_repeat.sh <dl> <scratch>` | 0 |

`control` and `score` were not run. The repeat remakes the counts, forecasts and sensitivity file under
`PYTHONHASHSEED` 0 to 4: all 25 comparisons are byte-identical. The forecast code was moved into `power()` after the counts and
forecast were committed, and the repeat compares against those committed files.

## Where the plan was off

* It lists `control` and `score` among the commands and says the repeat makes "all" again. Only the
  stages before the stop exist.
* It did not foresee how few strata can vary. No bar, seed or unit rule changed.
