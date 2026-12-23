# T1696: do the run-length twins of one stroke lean together on a page?

**Verdict: supported.** A page that leans to the longer run in one `e` or `i` twin leans the same way
in its other twins of that stroke. In `IT2a` the mean product is 1.042, p = .0001, and none of the
10,000 permutations reaches it. `GC2a` agrees (.932, p = .0001). The result rests on Currier B.

The rule calls this a stroke-count habit of the hand. The test does not separate that from anything
else that differs between pages, such as section, hand or how a transcriber counted strokes.

Issue #1299. Method and rule: [plan.md](plan.md), pushed before any value it judges. No decoding.

## Deciding values (`IT2a`)

| Step | Value | Bar | Result |
|---|---|---|---|
| Forecast: shared-plant copies with p < .01 | 1,000 of 1,000 | 970 | pass |
| Positive control: copies with p < .01 | 20 of 20 | 18 | pass |
| Pooled mean product, p | .0001 (1.042; null q99 .107, max .218) | < .01 supported, > .05 refuted | supported |

The cells hold 574 products (440 `e`, 134 `i`) in 71 page-and-class units on 48 pages.

## Not deciding

| Group | `IT2a` units | `IT2a` mean product | `IT2a` p | `GC2a` units | `GC2a` mean product | `GC2a` p |
|---|---|---|---|---|---|---|
| all | 71 | 1.042 | .0001 | 77 | .932 | .0001 |
| `e` | 40 | .533 | .0001 | 40 | .488 | .0001 |
| `i` | 31 | 2.714 | .0001 | 37 | 2.092 | .0001 |
| Currier A | 2 | -.015 | .449 | 1 | 1.106 | .107 |
| Currier B | 69 | 1.050 | .0001 | 76 | .932 | .0001 |
| `e`, Currier B | 38 | .538 | .0001 | 39 | .487 | .0001 |
| `i`, Currier B | 31 | 2.714 | .0001 | 37 | 2.092 | .0001 |

* Currier A has too few pages with two qualifying twins to say anything either way.
* The other reading of the statistic (mean over page and class) gives 1.126 in `IT2a` and 1.318 in
  `GC2a`, both p = .0001.
* The other reading of the plant (+.6 or -.6 by coin) also passes 1,000 of 1,000 in both files.
* `GC2a` passes its forecast (1,000 of 1,000) and control (20 of 20).

| Arm of 20 copies | `IT2a` p < .01 | `IT2a` p > .05 | `IT2a` largest | `GC2a` p < .01 | `GC2a` p > .05 | `GC2a` largest |
|---|---|---|---|---|---|---|
| shared plant (control) | 20 | 0 | 1.020 | 20 | 0 | 1.204 |
| unplanted | 0 | 19 | .086 | 1 | 19 | .103 |
| independent twin leans | 2 | 18 | .137 | 3 | 14 | .194 |

## What the plan got wrong or left out

* **The permutation p is not calibrated against "each twin leans on its own".** Independent twin leans
  of SD .6 give p < .01 in 2 of 20 copies (`IT2a`) and 3 of 20 (`GC2a`). The null has no lean at all,
  so it is too narrow when twins lean separately. The rule would have called those copies supported.
  Here the size separates the readings: the observed 1.042 and .932 are several times the largest
  independent copy (.137, .194). That comparison was not fixed in advance, and 20 copies at one SD do
  not bound it. The bar is unchanged.
* The plan's inputs table leaves out `results/t442/t442b_tables.json`, which the loader reads to render
  `GC2a`. The script does not check its hash. It is
  `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f`.

## Limits

* Strata hold Currier language, not section or hand. This run did not split by them.
* A run of `e` or `i` strokes is counted by eye. `IT2a` and `GC2a` read the same ink, so their
  agreement does not rule out a shared reading habit on faint or crowded pages.
* The statistic pairs twins within one stroke class. It says nothing about `e` with `i` (T1690).

## Files

| File | Holds |
|---|---|
| `cells_*.json` | twins per page and class with tokens and summed `V`, and the product counts |
| `forecast_*.json` | power from counts alone |
| `control_*.json`, `null_arm_*.json`, `independent_arm_*.json` | the three arms |
| `score_*.json` | p per group and `z` per page and twin |

## Commands

Python 3.10, standard library, one process at below-normal priority. The checkout needs `scripts/`
and `results/t442`, `t1663`, `t1679` and `t1696`.

| Command | Exit |
|---|---|
| `python -B -s scripts/t1696.py check` | 0 |
| `bash scripts/t1696_phase.sh cells <dl>` | 0 (see below) |
| `bash scripts/t1696_phase.sh forecast <dl>` | 0 |
| `bash scripts/t1696_phase.sh control <dl>` | 0 |
| `bash scripts/t1696_phase.sh score <dl>` | 0 |
| `bash scripts/t1696_repeat.sh <dl> <scratch>` | 0 |

The first `cells` run exited 1 for `GC2a`: the checkout lacked `results/t442`. It wrote no `GC2a` file.
With the folder added, both files ran and exited 0.

The repeat remade all 12 output files under each of hash seeds 0 to 4. All 60 comparisons are byte-identical, and each of its 40 phase runs exited 0.
