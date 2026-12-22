# T688 · Neither ZL section shows a steady decline inside the line

**Flat in A and B under the registered rule.** Both 95% page intervals include zero.
A's lower endpoint falls just below zero. The estimates allow modest increases or
decreases, so the label does not establish that length stays constant. A crowding
gradient required the entire interval below both zero and B2's mean, the lowest in
the retained panel.

All readings give a positive point estimate in A and a negative one in B. GC A
alone has an interval wholly above zero. In the secondary fits, **both ZL sections
rise in the first third** of the interior. Their last-third intervals include zero.
A single slope can miss such changes in direction.

[Frozen list and full rule](plan.md) · [Plant results and slopes by third](tables.md)
· [Panel sources](../t652/sources.md) · [Transcriptions](../t442/sources.md)

![Mean slope and 95% whole-page interval for each retained sample](t688.svg)

## Sample and controls

[T687](../t687/README.md) stopped when D3 recovered too few plants. No observed slope had
been computed. This follow-up used the earlier line counts to define a minimum and
extended the plant check to every candidate. The minimum excluded D2, D3, D4 and P1.
IT2a A met it exactly. GC2a A was an explicit exception for secondary reporting.

Every candidate passed. V06 met the minimum recovery rate exactly. Both ZL sections
passed all trials. After regenerating T687's eligibility and shuffle summaries, the
analysis froze the list in commit `34ca71c` before measuring the observed slopes.

| Control | Observed | Required |
|---|---:|---:|
| Absolute mean of 4,600 standardized shuffles | 0.028215 | ≤ 0.05 |
| Pooled variance | 0.998569 | 0.9 to 1.1 |
| Largest absolute text mean in standard errors | 2.81165 | ≤ 3.5 |
| Recovery of a −0.2 slope per text | 18 to 20 of 20 | ≥ 18 |
| Retained manuscripts | 17 | ≥ 12 |

## Slopes within lines

Use continuing lines inside each paragraph or block with at least six retained words.
Keep the [T687](../t687/plan.md) split and readability checks. Divide lengths by the
text's population SD over eligible lines, including both ends. For each line discard
the first and last words, then regress the remaining lengths on relative position
from zero to one. A negative slope indicates shorter words toward the right.
Average equally over lines. Low and High give the 95% percentile interval over 2,000
whole-page draws. Null SD measures variation under random order within each interior.

| Text | Pages | Lines | Mean | Low | High | Null-SD | Mean/null-SD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | 66 | 3391 | -0.006754 | -0.042797 | +0.030754 | 0.0229592 | -0.2942 |
| B2 | 10 | 588 | -0.107215 | -0.182535 | -0.035047 | 0.0531803 | -2.0161 |
| B3 | 17 | 806 | -0.039693 | -0.103906 | +0.020839 | 0.0481037 | -0.8252 |
| V06 | 56 | 583 | +0.056622 | -0.065888 | +0.182902 | 0.0562535 | +1.0065 |
| VA | 30 | 1024 | -0.012687 | -0.082055 | +0.057438 | 0.0357321 | -0.3551 |
| VC | 57 | 755 | -0.009645 | -0.101421 | +0.077935 | 0.0436591 | -0.2209 |
| D1 | 21 | 1218 | +0.034651 | -0.041229 | +0.106339 | 0.0386105 | +0.8974 |
| H1 | 121 | 7003 | -0.022980 | -0.053809 | +0.007495 | 0.0158922 | -1.4460 |
| H2 | 62 | 674 | +0.023488 | -0.063065 | +0.112757 | 0.0496885 | +0.4727 |
| H3 | 122 | 1762 | -0.015473 | -0.061619 | +0.031384 | 0.0295799 | -0.5231 |
| H4 | 113 | 563 | +0.071873 | -0.040125 | +0.185779 | 0.0589599 | +1.2190 |
| H5 | 82 | 1291 | -0.045177 | -0.110679 | +0.019472 | 0.0392466 | -1.1511 |
| H7 | 451 | 5936 | +0.007211 | -0.026921 | +0.040628 | 0.0175499 | +0.4109 |
| H9 | 88 | 935 | +0.000791 | -0.090863 | +0.086325 | 0.0435936 | +0.0181 |
| H11 | 106 | 3786 | +0.019083 | -0.016726 | +0.056660 | 0.0204836 | +0.9316 |
| H12 | 444 | 6552 | +0.005135 | -0.024068 | +0.032727 | 0.0162893 | +0.3153 |
| H13 | 184 | 4392 | +0.005076 | -0.035690 | +0.047736 | 0.0213773 | +0.2374 |
| ZL3b-A | 111 | 525 | +0.104602 | -0.001138 | +0.211671 | 0.0497699 | +2.1017 |
| ZL3b-B | 82 | 1043 | -0.045410 | -0.127013 | +0.036367 | 0.0321934 | -1.4105 |
| IT2a-A | 110 | 500 | +0.097539 | -0.018476 | +0.212684 | 0.0517879 | +1.8834 |
| IT2a-B | 82 | 1050 | -0.010152 | -0.097256 | +0.079821 | 0.0323188 | -0.3141 |
| GC2a-A | 110 | 486 | +0.186563 | +0.076233 | +0.299731 | 0.0521994 | +3.5741 |
| GC2a-B | 82 | 968 | -0.025285 | -0.100568 | +0.047586 | 0.0326264 | -0.7750 |

The [first and last thirds](tables.md#interior-thirds) keep the full interior's
position scale and include their cut points. A line can contribute just two words
per third. These fits and the IT and GC readings do not affect the decisions.

T667 measured differences at the ends of lines. Its contrasts cannot establish
a trend inside the line. The readings share pages and the GC conversion used ZL
and IT as references. Page intervals do not reflect uncertainty from split-word
heuristics, editorial choices, shared texts or selecting the lowest panel mean.
Word counts and positions alone cannot measure physical crowding.

## Reproduction

Run from the worktree root with the T667 cache. The first command checks the
frozen list again before scoring. Append `--gate` to print only the list and stop.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t688_slope.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t688/tables.md -
nice -n 10 python3 -I -B scripts/t688_graph.py
```

A fresh run reproduced the tables byte for byte. The following deliberate errors
each caused a nonzero exit when appended to the first Python command.

| Option | Check |
|---|---|
| `--mutate=count` | Inclusive line minimum |
| `--mutate=hits` | Inclusive recovery minimum |
| `--mutate=panel` | Minimum panel size |
| `--mutate=freeze` | Exact match to the committed gate list |
| `--mutate=noise` | Exact slope variance |
| `--mutate=sign` | Planted shift |
| `--mutate=touch` | Decision at a touching interval |
| `--mutate=third` | Local slope |
