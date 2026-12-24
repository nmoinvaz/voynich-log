# T1790: does Timm's self-citation text keep its words to its pages like the Voynich?

Issue #1396. Plan: [plan.md](plan.md). A new test, not a recount. Measure only, no decoding.

## Verdict: refuted

The hypothesis was that the Voynich's page-bound share exceeds self-citation's. It does not: Timm's share is above IT2a's at both page sizes. A text with no plaintext reaches a page-topic share of the Voynich's size.

![Topic share by text](topic_share.svg)

## Deciding values

Medians of five seeds. Supported needed IT2a minus Timm above +.03 at both sizes. Refuted needed it at or below 0 at both.

| pages as | IT2a | Timm | IT2a minus Timm | supported (> +.03) | refuted (<= 0) |
|---|---:|---:|---:|---|---|
| A | .3521 | .3964 | -.0443 | no | yes |
| B | .2086 | .2815 | -.0729 | no | yes |

Under means, T1785's statistic, the differences are -.0463 and -.0770, and the verdict is the same.

| text | A median | A seeds | B median | B seeds |
|---|---:|---|---:|---|
| IT2a | .3521 | .3070 to .3734 | .2086 | .1848 to .2331 |
| Timm | .3964 | .3720 to .4097 | .2815 | .2597 to .3261 |
| Timm, lines dealt at random (not deciding) | .0769 | .0310 to .0933 | .0544 | .0046 to .0726 |
| Naibbe (not deciding) | .0751 | .0551 to .1007 | .0655 | .0523 to .0715 |

At B size every Timm seed is above every IT2a seed. At A size the two ranges barely touch.

On its own 29-line pages (not deciding) Timm's median share is .3384, at 258 words a page.

T1785's herbal and recipe texts have mean shares of at most .0538.

## Gate

Passed, and committed before any Timm share ([gate.md](gate.md), ba19e877).

| check | value | bar | result |
|---|---|---|---|
| T1785's gate output, rerun | byte-identical | equal | pass |
| positive control, smallest share rise of 10 | +.0509 | >= .04 | pass |
| negative control, largest share of 10 | .0315 | <= .05 | pass |
| neighbor pairs, smallest herbal or recipe control | 6,470 | >= 3,000 | pass |
| IT2a rows against T1785's `score.json` | every field equal | equal | pass |
| Timm neighbor pairs, both page sizes | 9,632 | >= 3,000 | pass |

## How to read it

**The share is a ratio.** In bits (means over seeds), Timm has more page topic than IT2a at A size and less at B size.

| text | A link | A page topic | B link | B page topic |
|---|---:|---:|---:|---:|
| IT2a | .0787 | .0274 | .1597 | .0340 |
| Timm | .0995 | .0392 | .0999 | .0289 |

At B size Timm's share is higher because its link is weaker, not because it holds more page topic.

**The generator binds words to pages by design.** Its file header says `method.sourceChooser=page`: it copies from earlier lines of the current page. The result shows that such copying is enough to give a share this large. It does not show that the Voynich was made that way, or that the Voynich's page-bound part is not subject matter.

Other limits:

* Timm is one output, from one generator seed (19). The seed ranges above measure shuffle noise only.
* The share mixes page-bound and line-bound words. See the floor below.

## What the plan got wrong

The forecast said the floor was near .03 or lower. That was the Latin Bible's. Timm's own floor, with its lines dealt to pages at random, is .077 (A) and .054 (B).

No bar and no verdict changes, since the rule compares raw shares. IT2a's floor was not measured, so no floor-corrected comparison can be made. Taking the floor off Timm alone would give IT2a minus Timm of +.033 (A) and -.019 (B), which reads as undecided. That compares a corrected share with an uncorrected one, so it is not a valid reading.

## Departures

* **Pin check.** T1785's `git diff --quiet ceaec744` now exits 1 on `origin/main`, because four exploratory files added later match its glob. `scripts/t1790_run.sh` adds `--diff-filter=a`. No pinned file was modified or deleted. The coordinator approved this before any run. T1785's files are untouched.
* **Median.** The issue says median and T1785 used the mean. The plan fixed the median for both texts.
* **Added row.** Timm's lines dealt at random, not deciding.

## Commands

| command | exit | byte-identical |
|---|---:|---|
| `scripts/t1790_run.sh gate` (two runs) | 0, 0 | cmp 0 |
| `scripts/t1790_run.sh score` (two runs) | 0, 0 | cmp 0 |
| `python3.14 -I -B scripts/t1790_graph.py` (two runs) | 0, 0 | cmp 0 |

Full rows are in [score.md](score.md) and `score.json`. The solver was not built or called; the last solver commit at this checkout is 73d38a1c.

## Recommended tasks

* **Compare IT2a's and Timm's shares above their own floors.** Measure IT2a's share with its lines dealt to pages at random. Why: part of Timm's share survives the dealing. Accept: self-citation fails to match if IT2a's share minus its floor exceeds Timm's by more than .03 at both sizes. Depends on T1790.
* **Score Timm at further generator seeds.** Why: one output. Accept: the median share over five seeds is at or above IT2a's at both sizes. Depends on T1790.
