# T1712: do run-length twins lean together against a null that keeps each twin's own page lean?

**Verdict: supported.** The twins of one stroke lean the same way on a page by far more than their own
page leans give when aligned by chance. In `IT2a` the mean product is 1.042, p = .0001, and none of
the 10,000 permutations reaches it (null q99 .222, largest .394). `GC2a` agrees (.932, p = .0001).

The rule calls this a shared stroke-count lean per page. The result rests on Currier B, and the test
does not separate a writing habit from how a transcriber counted strokes on a page.

Issue #1317. Method and rule: [plan.md](plan.md), pushed before any value it judges. The observed
mean product was already known from T1696. Its p under this null was not. No decoding.

## Deciding values (`IT2a`)

| Step | Value | Bar | Result |
|---|---|---|---|
| Calibration: independent-twin copies with p < .01 | 0 of 20 | at most 1 | pass |
| Forecast: shared ±.6 copies with p < .01 | 1,000 of 1,000 | 970 | pass |
| Positive control: shared ±.6 copies with p < .01 | 20 of 20 | 18 | pass |
| Mean product over 574 twin pairs, p | .0001 (1.042) | < .01 supported, > .05 refuted | supported |

## Exploratory (`GC2a`)

| Step | Value | Bar | Result |
|---|---|---|---|
| Calibration | 0 of 20 | at most 1 | pass |
| Forecast | 1,000 of 1,000 | 970 | pass |
| Positive control | 20 of 20 | 18 | pass |
| Mean product over 686 twin pairs, p | .0001 (.932; null q99 .212, max .368) | as above | supported |

## Not deciding

**The test has about its stated size.** Of 1,000 `IT2a` copies with independent twin leans, 7 give
p < .01 and 47 give p at or below .05. Their mean product has median -.003 and largest .232. The
weakness the plan named, a null too narrow under independent leans, does not show.

| Reading | `IT2a` mean product | `IT2a` p | `IT2a` null mean | `GC2a` mean product | `GC2a` p | `GC2a` null mean |
|---|---|---|---|---|---|---|
| deciding | 1.042 | .0001 | -.003 | .932 | .0001 | -.007 |
| permuted only among paired cells | 1.042 | .0001 | -.005 | .932 | .0001 | -.007 |
| permuted within section and hand | 1.042 | .0001 | .124 | .932 | .0001 | .102 |
| cells remade with section and hand strata | 1.112 | .0001 | .009 | 1.002 | .0001 | .011 |

| Group | `IT2a` mean product | `IT2a` p | `IT2a` p, within section and hand | `GC2a` mean product | `GC2a` p | `GC2a` p, within section and hand |
|---|---|---|---|---|---|---|
| `e` | .533 | .0001 | .0003 | .488 | .0001 | .0001 |
| `i` | 2.714 | .0001 | .0001 | 2.092 | .0001 | .0001 |
| Currier A | -.015 | .537 | .671 | 1.106 | .378 | .489 |
| Currier B | 1.050 | .0001 | .0001 | .932 | .0001 | .0001 |

* Permuting within section and hand lifts the null mean to about .12. So part of the alignment goes
  with section or hand. The observed value stays well above the null (q99 .353 in `IT2a`, .317 in
  `GC2a`).
* Currier A has 1 or 2 page-and-class units with two qualifying twins. It says nothing either way.

## Commands

Python 3.10, standard library, one process at below-normal priority. The checkout needs `scripts/`
and `results/t442`, `t1679` and `t1696`.

| Command | Exit |
|---|---|
| `python -B -s scripts/t1712.py check` | 0 |
| `bash scripts/t1712_phase.sh calibration <dl>` | 0 |
| `bash scripts/t1712_phase.sh forecast <dl>` | 0 |
| `bash scripts/t1712_phase.sh control <dl>` | 0 |
| `bash scripts/t1712_phase.sh score <dl>` | 0 |
| `python -B -s scripts/t1712.py size IT2a <dl>` (hash seed 0) | 0 |
| `bash scripts/t1712_repeat.sh <dl> <scratch>` | 0 |

The repeat remade all 9 output files under hash seed 1, and the 6 calibration, control and score files
again under 2, 3 and 4. All 27 comparisons are byte-identical, and each of its 27 runs exited 0. For
seeds 2 to 4 it copies the committed forecast files, which the control reads as its gate.

## What the plan got wrong or left out

No value or reading changes.

* The inputs table leaves out files the scripts also read and hash: `results/t1679/cells_*.json`,
  `results/t442/t442b_tables.json`, `scripts/t1600.py`, `t442_ivtff.py` and `t442_load.py`.

## Limits

* The null breaks which page of one twin meets which page of another. Anything that differs between
  pages and is not in the strata can align them: section, hand, layout, or how faint or crowded ink
  was counted. Only section and hand were looked at, and not as a deciding step.
* `IT2a` and `GC2a` read the same ink, so their agreement does not rule out a shared reading habit.
* The statistic pairs twins within one stroke class. It says nothing about `e` with `i`.
* It does not say how much of each twin's page lean is shared.

## Files

| File | Holds |
|---|---|
| `calibration_*.json` | 20 independent-twin copies |
| `forecast_*.json` | power from counts alone |
| `control_*.json` | 20 shared-lean copies |
| `score_*.json` | p per group, deciding and not |
| `size_IT2a.json` | 1,000 independent-twin copies |
