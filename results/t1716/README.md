# T1716: do the twins of one glyph pair lean together against a null that keeps each twin's own page lean?

**Verdict: supported.** Twins of one glyph pair lean the same way on a page by more than their own
page leans give when aligned by chance. In `IT2a` the mean product is .413, p = .0001, and none of the
10,000 permutations reaches it (null q99 .109, largest .216). `GC2a` agrees (.411, p = .0001).

The rule calls this "one habit per letter pair per page". The test shows the agreement, not its cause.
Nearly half of the value is what permuting within section and hand already gives by chance (.191).
The result rests on Currier B.

Issue #1321. Method and rule: [plan.md](plan.md), pushed before any value it judges. No decoding.

![Mean product per glyph pair against the null](score.svg)

## Deciding values (`IT2a`)

| Step | Value | Bar | Result |
|---|---|---|---|
| Calibration: independent-twin copies with p < .01 | 0 of 20 | at most 1 | pass |
| Forecast: shared ±.6 copies with p < .01 | 1,000 of 1,000 | 970 | pass |
| Positive control: shared ±.6 copies with p < .01 | 20 of 20 | 18 | pass |
| Mean product over 1,413 twin pairs, p | .0001 (.413) | < .01 supported, > .05 refuted | supported |

## Exploratory (`GC2a`)

| Step | Value | Bar | Result |
|---|---|---|---|
| Calibration | 0 of 20 | at most 1 | pass |
| Forecast | 1,000 of 1,000 | 970 | pass |
| Positive control | 20 of 20 | 18 | pass |
| Mean product over 1,618 twin pairs, p | .0001 (.411; null q99 .099, max .185) | as above | supported |

## Not deciding

**By glyph pair and Currier language.** "Within" permutes `z` only among pages of one section, hand and
language.

| Group | Twin pairs (`IT2a`) | `IT2a` mean product | `IT2a` p | `IT2a` within: null mean | `IT2a` within: p | `GC2a` mean product | `GC2a` p | `GC2a` within: p |
|---|---|---|---|---|---|---|---|---|
| all | 1,413 | .413 | .0001 | .191 | .0001 | .411 | .0001 | .0001 |
| ch/sh | 200 | .470 | .0009 | .149 | .0063 | .517 | .0002 | .0008 |
| o/qo | 711 | .564 | .0001 | .328 | .0002 | .540 | .0001 | .0001 |
| t/k | 502 | .176 | .0022 | .013 | .0018 | .150 | .0051 | .0053 |
| Currier A | 13 | .743 | .025 | .271 | .071 | .182 | .469 | .302 |
| Currier B | 1,400 | .410 | .0001 | .190 | .0001 | .413 | .0001 | .0001 |

* All three pairs pass .01 on their own in both files, under both permutations. t/k is the weakest.
* Section or hand carries much of the o/qo value, some of ch/sh, and almost none of t/k.
* Currier A has 13 twin pairs in `IT2a` and 18 in `GC2a`. It says nothing either way.

**The size of the test.** Of 1,000 `IT2a` copies with independent twin leans, 7 give p < .01 and 49 give
p at or below .05. Their mean product has median -.003 and largest .148. The null is not too narrow
in the way the plan feared.

**The size of the lean.** The observed .413 lies below all 20 planted ±.6 copies (.493 to .780). So the
shared part is smaller than the planted one.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes, on `macmini-m5-pro`.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1716.py check` | 0 |
| `bash scripts/t1716_phase.sh cells <dl>` | 0 |
| `bash scripts/t1716_phase.sh calibration <dl>` | 0 |
| `FILES=IT2a bash scripts/t1716_phase.sh forecast <dl>` | 0 |
| `FILES=GC2a bash scripts/t1716_phase.sh forecast <dl>` | 0 |
| `FILES=IT2a bash scripts/t1716_phase.sh control <dl>` | 0 |
| `FILES=GC2a bash scripts/t1716_phase.sh control <dl>` | 0 |
| `bash scripts/t1716_phase.sh score <dl>` | 0 |
| `python3.14 -B -s scripts/t1716.py size IT2a <dl>` (hash seed 0) | 0 |
| `SEEDS="2 3 4" bash scripts/t1716_repeat.sh <dl> <scratch>` | 0 |
| `SEEDS=1 bash scripts/t1716_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1716_graph.py` | 0 |

The repeat remade all 11 output files under hash seed 1, and the 8 cell, calibration, control and score
files again under 2, 3 and 4. All 35 comparisons are byte-identical, and each of the 35 runs exited 0.
For seeds 2 to 4 it copies the committed forecast files, which the control reads as its gate. A second
run of the graph script gave the same SVG.

## What the plan got wrong or left out

No value or reading changes.

* The inputs table leaves out files the script also hashes: `scripts/t1600.py`, `t442_ivtff.py`,
  `t442_load.py` and `results/t442/t442b_tables.json`.
* The two run scripts gained `FILES` and `SEEDS` options after the plan, to split runs between two
  processes. Their defaults are what the plan lists.
* The self-test failed before the plan was pushed, on an assertion of its own that took the wrong
  slice of the group names. Only that line changed.

## Limits

* The null breaks which page of one twin meets which page of another. Anything that differs between
  pages and is not in the strata can align them: section, hand, subject, layout, or a reading habit.
* Forms carried over from nearby words would also give a shared page lean. This test does not separate
  that from a habit kept through a page.
* `IT2a` and `GC2a` read the same ink, so their agreement does not rule out a shared reading habit.
* It does not say how much of each twin's page lean is shared.

## Files

| File | Holds |
|---|---|
| `cells_*.json` | tokens and `V` per page, pair and twin |
| `calibration_*.json` | 20 independent-twin copies |
| `forecast_*.json` | power from counts alone |
| `control_*.json` | 20 shared-lean copies |
| `score_*.json` | p per group, deciding and not |
| `size_IT2a.json` | 1,000 independent-twin copies |
| `score.svg` | the graph above |
