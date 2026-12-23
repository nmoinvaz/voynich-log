# T1634: does the line drift differ between rectos and versos?

**Verdict: control-failed.** The manuscript was not scored. A planted side difference of .03 gave an
interval excluding 0 in 17 of 20 copies, against a bar of 18. Whether the drift differs by side stays
open. Rule and choices: [plan.md](plan.md).

## Controls (deciding)

GC2a shuffled within each line. The statistic is D on versos minus D on rectos, the token-weighted mean
over ch/sh, o/qo and t/k. Intervals are 95% from 1,000 bootstraps of pages within side.

| Arm | Planted D, rectos / versos | Wanted | Copies that did | Bar | Mean difference | Mean half width | Result |
|---|---|---|---:|---:|---:|---:|---|
| planted | +.02 / +.05 | interval excludes 0 | 17 | 18 | +.0334 | .0190 | **missed** |
| equal | +.035 / +.035 | interval includes 0 | 20 | 18 | +.0002 | .0192 | met |

All 17 intervals that exclude 0 lie above it. The three that include it are copies 4, 8 and 13
(+.0151, +.0192, +.0155). Every plant reached its target. Every copy's values are in
[control.md](control.md).

![Each control copy's difference and interval](control.svg)

## Values not computed

No D by side was computed on the real text, in GC2a or IT2a. That includes each pair's D by side and by
Currier language and hand, which the issue asks to be reported without deciding. `score` stops when
`control.json` says the control failed.

## Frame

| Reading | Rectos | Versos | Paragraph lines r / v | Twin pairs ch/sh, o/qo, t/k |
|---|---:|---:|---|---|
| GC2a | 88 | 85 | 1,789 / 1,615 | 15, 22, 24 |
| IT2a | 88 | 85 | 1,785 / 1,613 | 15, 22, 22 |

Dropped pages and every twin pair are in [pages.md](pages.md) and [pairs.md](pairs.md), committed before any
position was computed. GC2a has fewer twin pairs than in T1607 (19, 23, 25) because foldout pages add no
tokens here.

## Why it missed (added after the result)

The interval's half width, .019, is about two thirds of the planted difference. A normal approximation puts
the chance that one copy's interval excludes 0 near .87, and the chance of 18 or more of 20 near even. So
17 is what a test of this size would often give. The approximation was not part of the rule and changes
nothing: the bar stands.

For the same reason "refuted" was close to out of reach. An interval this wide lies within -.02 and +.02
only if the difference is within .001 of 0. No copy of either arm met that.

## What the plan got wrong

- The commands list `score` and, after it, a graph of the score. Neither applies: the control failed, so
  [control.svg](control.svg) graphs the control, and `lists` alone was remade under `PYTHONHASHSEED` 0 to 4.
  The control was remade once, under seed 2.
- The plan's expected half width, near .02, held.

No bar was changed.

## How far this goes

- It says nothing about whether the drift differs between rectos and versos.
- A difference of .03 is most of the drift itself (.034 to .057 in T1607). A smaller one would be harder
  still to see with these pages.
- The equal arm shows that the test did not report a difference where none was planted.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library, one process. `<dl>` is the download
folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1634.py check` | 0 |
| `python3.14 -B -s scripts/t1634.py lists <dl>` | 0 |
| `python3.14 -B -s scripts/t1634.py control <dl>` | 0 |
| `python3.14 -B -s scripts/t1634_graph.py` | 0 |
| `bash scripts/t1634_repeat.sh <dl> <scratch>` | 0 |

The last command remakes `lists` under `PYTHONHASHSEED` 0 to 4 and `control` under seed 2, and compares
each output with the committed one. All 17 comparisons are byte-identical.
