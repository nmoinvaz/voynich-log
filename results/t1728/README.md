# T1728: is the page a unit of the twin lean, with the no-carry gate written as a size check?

Issue #1334. Plan: [plan.md](plan.md), pushed as c1f46332 before any value it judges.

## Verdict: mixed

In `IT2a` the two halves of a page lean alike more than the bottom of a page and the top of the
next: `G = +0.208`. The two-sided `p` is .0246. That is under the refuting bar of .05 and over the
supporting bar of .01.

The test does not settle whether the page is a unit of the lean.

## Deciding values (IT2a)

| Gate or value | Value | Bar | Result |
|---|---|---|---|
| Positive control: page-arm copies with `p < .01`, `G > 0` | 20 of 20 | at least 18 | passed |
| Page arm: copies with `p < .01`, `G > 0` | 1,000 of 1,000 | at least 970 | passed |
| Size check: drift copies with `p < .01`, either sign | 5 of 1,000 | at most 20 | passed |
| `p` of the observed `G = +0.208` | .0246 | supported below .01, refuted above .05 | **mixed** |

`r(top, bottom)` is .687 and `r(bottom, next top)` is .479, over 65 page pairs.

`GC2a` (exploratory) passed its gates: 20 of 20, 1,000 of 1,000 and 9 of 1,000. It gives
`G = +0.129`, `p = .096`, over 67 pairs. The rule would read that as refuted. `score_GC2a.json`
carries that label, but only `IT2a` decides.

![Swap null of G with the observed value, both files](null.svg)

## Reported, not deciding

| Pairs | `IT2a` pairs | `G` | `p` | `GC2a` pairs | `G` | `p` |
|---|---|---|---|---|---|---|
| All | 65 | +0.208 | .025 | 67 | +0.129 | .096 |
| Same leaf | 35 | +0.178 | .180 | 38 | +0.122 | .227 |
| Facing | 24 | +0.238 | .123 | 23 | +0.106 | .429 |
| Other | 6 | +0.499 | .379 | 6 | +0.835 | .254 |
| Currier B alone | 57 | +0.193 | .046 | 60 | +0.124 | .111 |
| Currier A alone | 8 | +0.793 | .188 | 7 | +0.034 | .827 |

| Class | `IT2a` pairs | `G` | `p` | `GC2a` pairs | `G` | `p` |
|---|---|---|---|---|---|---|
| ch/sh | 72 | -0.062 | .613 | 80 | +0.020 | .859 |
| o/qo | 59 | +0.187 | .128 | 62 | +0.097 | .419 |
| t/k | 61 | +0.138 | .295 | 62 | +0.111 | .341 |
| `e` runs | 49 | +0.398 | .020 | 49 | +0.361 | .027 |
| `i` runs | 41 | +0.199 | .191 | 43 | +0.269 | .057 |
| Weighted by pairs | | +0.151 | .021 | | +0.148 | .014 |

No class is below .01. The class rows are not corrected for their number.

| Planted copies, not deciding | `IT2a` | `GC2a` |
|---|---|---|
| Separate page lean per class: `p < .01`, `G > 0` | 175 of 200 | 180 of 200 |
| Drift, step noise SD .6: `p < .01` | 0 of 200 | 3 of 200 |
| Drift as deciding: `p < .05` | 38 of 1,000 | 43 of 1,000 |
| Unplanted redeals: `p < .01` | 0 of 20 | 0 of 20 |

The page arm's pass depends on the rule's one shared lean. A separate lean per class would have
missed 970 of 1,000.

## A reading made after the score

This compares the manuscript with the planted copies. The plan did not ask for it, and it decides
nothing.

| `IT2a` | `r(top, bottom)` | `r(bottom, next top)` | `G` |
|---|---|---|---|
| Manuscript | .687 | .479 | +0.208 |
| Page arm, median of 1,000 (range of `G`) | .878 | -.021 | +0.892 (+0.467 to +1.299) |
| Drift, median of 1,000 (range of `G`) | .420 | .410 | +0.013 (-0.464 to +0.560) |

No page-arm copy came near the observed `G`. A page lean of SD .6 with nothing carried over does not
describe the manuscript. Something is shared across the page turn. It need not be a drifting scribe:
section, hand or subject within a quire would do the same, since the strata hold only Currier
language, class, twin and place in the line.

The excess within the page is also open. A paragraph lean (T1678) would raise it with no page
setting at all, as the plan says.

## What the plan got wrong

Nothing found that changes a value. The two readings of the page arm's sign agree: all 1,000 copies
with `p < .01` had `G > 0`. The size check counts either sign, 5 copies, of which 3 had `G > 0`.

T1724's drift arm had 5.7% of copies under `p = .05`. With new seeds the same plant gives 3.8%. That
fits a chance miss there.

## Checks

* The pairs and counts equal T1724's committed files byte for byte.
* Top plus bottom `O - E` equals T1701's published page `O - E` on every page it scores.

## Commands

Python 3.14, standard library, `nice -n 10`, one process per file. `<dl>` is the repository's `dl`
folder.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1728_run.py check` | 0 |
| `bash scripts/t1728_phase.sh cells <dl>` | 0, 0 |
| `bash scripts/t1728_phase.sh control <dl>` | 0, 0 |
| `bash scripts/t1728_phase.sh forecast <dl>` | 0, 0 |
| `bash scripts/t1728_phase.sh score <dl>` | 0, 0 |
| `bash scripts/t1728_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1728_graph.py` | 0 |

The repeat remade all four phases under `PYTHONHASHSEED=1`. All eight files were byte-identical
([repeat.log](repeat.log)). No value depends on set order.
