# T1606: is the vowel after ch and sh a per-page switch inside each Currier language?

**Verdict: control-failed.** The two-state beta-binomial does not find the planted switch in either
language, in either transcription. Under the plan the manuscript is not scored. This says nothing
for or against a switch inside Currier A or B.

No two-state fit of the manuscript's page counts was run. The one-state mean and overdispersion of
each language were computed, to build the controls.

## Deciding values (GC2a)

| Language | Eligible pages | Control | Passing draws | Bar | Met |
|---|---:|---|---:|---:|---|
| A | 92 | planted switch | 0 of 20 | 18 | **no** |
| B | 69 | planted switch | 0 of 20 | 18 | **no** |
| A | 92 | no switch | 20 of 20 | 19 | yes |
| B | 69 | no switch | 20 of 20 | 19 | yes |

A planted draw passes when dBIC is over 10 and at least 85% of pages get their planted state.

## ZL3b (exploratory)

| Language | Eligible pages | Control | Passing draws | Bar | Met |
|---|---:|---|---:|---:|---|
| A | 93 | planted switch | 0 of 20 | 18 | no |
| B | 69 | planted switch | 1 of 20 | 18 | no |
| A | 93 | no switch | 20 of 20 | 19 | yes |
| B | 69 | no switch | 20 of 20 | 19 | yes |

![dBIC of every control draw against the bar of 10](controls.svg)

## What the controls were built from

| File | Language | Share of o (one-state mu) | Overdispersion rho | Planted state means |
|---|---|---:|---:|---|
| GC2a | A | .650 | .128 | .547 and .804 |
| GC2a | B | .137 | .064 | .034 and .291 |
| ZL3b | A | .652 | .123 | .548 and .808 |
| ZL3b | B | .133 | .065 | .029 and .289 |

The planted gap is .257 in GC2a and .259 in ZL3b, half the gap between A and B.

## Why it failed (added after the result, decides nothing)

`scripts/t1606_power.py` rebuilds each planted draw and gives the two-state model the planted means,
overdispersion and weight.

| Cell | Pages placed, median (bar .85) | 2 x log likelihood gain, median | Largest | Needed for dBIC 10 |
|---|---:|---:|---:|---:|
| GC2a A | .766 | -1.1 | +1.2 | 23.6 |
| GC2a B | .928 | +3.0 | +9.1 | 22.7 |
| ZL3b A | .785 | -0.0 | +3.2 | 23.6 |
| ZL3b B | .928 | +4.9 | +14.6 | 22.7 |

* The one-state beta-binomial takes up most of the planted gap as extra overdispersion. Even the
  true two-state model barely beats it.
* In A the planted states overlap so much that fewer than 85% of pages can be placed in the median
  draw, with the parameters known.
* The fitter is not the cause. A compass search over all five parameters, without EM, from the
  planted values and the 20 fixed starts, raised dBIC by at most 0.33 over the gate's value on any
  of the 80 planted draws.

## Where the plan or the task was wrong

* The issue and the runner message assume EVA strings. GC2a, the deciding file, is in the v101
  alphabet. The plan, committed before any value, renders it with the T442b table (audited by T852).
  There is no second reading to report: nothing was scored.
* The positive control's bar is out of reach for this design, as the table above shows. The plant
  follows the issue's rule. The bar is unchanged.
* EM starts that hit the 2000-round cap, of 400 per cell (20 draws of 20 starts):

| Cell | Planted | No switch |
|---|---:|---:|
| GC2a A | 75 | 9 |
| GC2a B | 4 | 13 |
| ZL3b A | 30 | 46 |
| ZL3b B | 0 | 23 |

* The first version of `t1606_run.sh` wrote progress logs into `results/`. The logs were not
  committed. The script now takes a log folder, and the rerun with it reproduced all gate files.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` any empty folder.

| Command | Commit of the script | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1606_lib.py` (self-test) | 6b8b9985 | 0 |
| `sh scripts/t1606_run.sh pos DL results/t1606 0` | 6b8b9985 | 0 |
| `sh scripts/t1606_run.sh neg DL results/t1606 0` | 6b8b9985 | 0 |
| `sh scripts/t1606_repeat.sh DL <scratch>` (both controls, hash seed 1, `cmp` of 8 files) | this one | 0 |
| `python3.14 -B -s scripts/t1606_power.py DL results/t1606 > results/t1606/power.txt` | this one | 0 |
| `python3.14 -B -s scripts/t1606_graph.py` | this one | 0 |

The eight gate files, `power.txt` and `controls.svg` are byte-identical between hash seeds 0 and 1.
Python runs used `nice -n 10`, at most 2 processes, except one graph rerun of under a second.

## Files

* `plan.md`: the rule, committed before any share, fit or control.
* `pos_*.json`, `neg_*.json`: every draw. `pos_*.txt`, `neg_*.txt`: the summary lines.
* `power.txt`: the table of the diagnostic.
