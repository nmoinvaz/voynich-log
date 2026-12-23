# T1655: does the line drift differ between rectos and versos, powered?

**Verdict: refuted.** In GC2a the drift on versos minus the drift on rectos is -.0090 (95% interval -.0286
to +.0079). The interval includes 0 and lies within -.03 and +.03. It is the pooled value over three glyph
pairs. One pair, o/qo, differs by side on its own, which the rule does not decide on. Rule and choices:
[plan.md](plan.md).

## Deciding values

| Value | Bar | Got | Result |
|---|---|---|---|
| forecast, planted arm | .97 or more per copy | .985 | met |
| forecast, equal arm | .97 or more per copy | .993 (.950 under the other reading, below) | met |
| twin pairs, ch/sh, o/qo, t/k | 5 or more each | 15, 22, 24 | met |
| planted arm (+.015 rectos, +.055 versos), intervals excluding 0 | 18 of 20 or more | 20, all above 0 | met |
| equal arm (+.035 both sides), intervals including 0 | 18 of 20 or more | 20 | met |
| GC2a interval excludes 0 (supported) | low above 0 or high below 0 | -.0286 to +.0079 | no |
| GC2a interval within the band (refuted) | -.03 or more and +.03 or less | -.0286 to +.0079 | yes |

The planted copies' mean difference is +.0435 (mean half width .0190), the equal copies' +.0002 (.0192).
Every plant reached its target. Every copy is in [control.md](control.md).

![Difference by group and glyph pair, with intervals](score.svg)

## By side and by Currier language (not deciding)

D is the drift on one side. The difference is versos minus rectos.

| Text | Group | Pair | D rectos | D versos | Difference | 95% interval |
|---|---|---|---:|---:|---:|---|
| GC2a | all | ch/sh | +0.0451 | +0.0574 | +0.0122 | -0.0225 to +0.0489 |
| GC2a | all | o/qo | +0.0535 | +0.0155 | -0.0380 | -0.0695 to -0.0066 |
| GC2a | all | t/k | +0.0401 | +0.0451 | +0.0050 | -0.0369 to +0.0424 |
| GC2a | all | all three | - | - | -0.0090 | -0.0286 to +0.0079 |
| GC2a | Currier A | ch/sh | -0.0099 | +0.0466 | +0.0565 | -0.0042 to +0.1181 |
| GC2a | Currier A | o/qo | +0.0455 | +0.0604 | +0.0150 | -0.0770 to +0.0816 |
| GC2a | Currier A | t/k | +0.0220 | +0.0531 | +0.0311 | -0.0564 to +0.1001 |
| GC2a | Currier A | all three | - | - | +0.0325 | -0.0107 to +0.0664 |
| GC2a | Currier B | ch/sh | +0.0647 | +0.0601 | -0.0047 | -0.0450 to +0.0387 |
| GC2a | Currier B | o/qo | +0.0567 | +0.0122 | -0.0445 | -0.0784 to -0.0141 |
| GC2a | Currier B | t/k | +0.0422 | +0.0456 | +0.0035 | -0.0424 to +0.0456 |
| GC2a | Currier B | all three | - | - | -0.0168 | -0.0369 to +0.0035 |
| IT2a | all | ch/sh | +0.0452 | +0.0538 | +0.0086 | -0.0260 to +0.0444 |
| IT2a | all | o/qo | +0.0520 | +0.0105 | -0.0415 | -0.0742 to -0.0097 |
| IT2a | all | t/k | +0.0377 | +0.0553 | +0.0176 | -0.0223 to +0.0575 |
| IT2a | all | all three | - | - | -0.0069 | -0.0248 to +0.0105 |
| IT2a | Currier A | ch/sh | -0.0146 | +0.0285 | +0.0431 | -0.0229 to +0.1058 |
| IT2a | Currier A | o/qo | +0.0315 | +0.0572 | +0.0258 | -0.0774 to +0.0972 |
| IT2a | Currier A | t/k | +0.0254 | +0.0714 | +0.0459 | -0.0455 to +0.1402 |
| IT2a | Currier A | all three | - | - | +0.0377 | -0.0078 to +0.0795 |
| IT2a | Currier B | ch/sh | +0.0690 | +0.0595 | -0.0095 | -0.0519 to +0.0322 |
| IT2a | Currier B | o/qo | +0.0539 | +0.0050 | -0.0490 | -0.0859 to -0.0170 |
| IT2a | Currier B | t/k | +0.0403 | +0.0541 | +0.0138 | -0.0316 to +0.0583 |
| IT2a | Currier B | all three | - | - | -0.0161 | -0.0359 to +0.0039 |

- o/qo drifts less on versos: -.0380 in GC2a, -.0415 in IT2a, and both intervals exclude 0. It comes from
  Currier B (-.0445 and -.0490). Currier A's value is positive, with a wide interval.
- This is one of many intervals, none corrected for the number looked at. It was not predicted. It is a lead
  for a new test, not a result.
- IT2a has no control of its own.
- One page per side has no Currier language and gives no value. The values by hand are in
  [score.md](score.md).

## How far this goes

- A pooled difference of .03 or more in either direction is outside the interval. The drift itself is .034
  to .057 in T1607.
- It does not say each glyph pair is equal by side.
- The low end, -.0286, is .0014 inside the band. Under T1634's band of -.02 to +.02 this would be mixed.
- A true zero was not certain to be called refuted: 18 of the 20 equal copies lie within the band.

## What the plan got wrong

- **The forecast rule has two readings.** For the equal arm the half width alone gives the interval's
  nominal .950 at every width, under the .97 floor, and the task would have ended as control-failed with
  nothing scored. The plan compared the half width with the spread of T1634's equal copies, which gives
  .993. This was chosen and pushed before any value by side. Under the other reading the verdict is
  control-failed and the values above are exploratory.
- The equal arm has T1634's plant and seeds. All 20 copies are identical to T1634's, so that bar was known
  to be met. The plan expected this.
- The plan's commands leave out the graph script.

No bar was changed.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library, one process. `<dl>` is the download
folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1655.py check` | 0 |
| `python3.14 -I -B scripts/t1655.py forecast` | 0 |
| `python3.14 -I -B scripts/t1655.py control <dl>` | 0 |
| `python3.14 -I -B scripts/t1655.py score <dl>` | 0 |
| `bash scripts/t1655_repeat.sh <dl> <scratch> score` | 0 |
| `bash scripts/t1655_repeat.sh <dl> <scratch> control` | 0 |
| `python3.14 -B -s scripts/t1655_graph.py` | 0 |

The repeat runs score a second time and under `PYTHONHASHSEED` 0 to 4, and remake the control under seed 2.
All 14 comparisons are byte-identical: 2 for the second run, 10 across the five seeds and 2 for the control.
