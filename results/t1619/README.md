# T1619: which other glyph choices drift along the line?

**Verdict: control-failed.** None of the 12 eligible substitution classes reliably sees a planted drift
of +.03, so none is decidable. The test says nothing about whether the drift is general or belongs to
T1607's three pairs. No D was computed on the manuscript, in GC2a or IT2a. Rule and choices:
[plan.md](plan.md).

The issue's 1,000-shuffle reading, reported as written, is **undecided**: 2 classes are decidable
(`d/e`, `l/r`) and the rule needs 3.

![Planted copies passing per class against the bar of 18](control.svg)

## Deciding values

| Value | Result | Bar | Met |
|---|---:|---:|---|
| Decidable classes, deciding reading | 0 of 12 | 3 or more | no |
| Decidable classes, as written | 2 of 12 | 3 or more | no |

Per class, of 20 copies. A class is decidable with 18 or more planted passes and at most 1 unplanted.
The deciding reading passes a copy at two-sided p of .000833 or less from 10,000 shuffles. The reading as
written passes it by T1607's three-part rule on 1,000 shuffles.

| Class | Twins | Planted (bar 18) | Unplanted (bar 1) | Decidable | Planted, as written | Unplanted, as written | Decidable, as written | \|D\| needed |
|---|---:|---:|---:|---|---:|---:|---|---:|
| `a/o` | 16 | 10 | 0 | no | 16 | 0 | no | .0314 |
| `ch/d` | 6 | 2 | 0 | no | 4 | 0 | no | .0497 |
| `ch/k` | 7 | 0 | 0 | no | 4 | 0 | no | .0639 |
| `ckh/d` | 5 | 0 | 0 | no | 8 | 1 | no | .0674 |
| `cth/d` | 5 | 0 | 0 | no | 8 | 0 | no | .0636 |
| `d/e` | 9 | 7 | 0 | no | 18 | 1 | yes | .0354 |
| `d/k` | 9 | 2 | 0 | no | 10 | 0 | no | .0480 |
| `e/o` | 6 | 2 | 0 | no | 11 | 0 | no | .0654 |
| `k/sh` | 5 | 0 | 0 | no | 1 | 0 | no | .0694 |
| `l/o` | 5 | 5 | 0 | no | 8 | 0 | no | .0635 |
| `l/r` | 18 | 14 | 0 | no | 19 | 0 | yes | .0241 |
| `o/y` | 6 | 2 | 0 | no | 6 | 0 | no | .0466 |

`|D| needed` is what a class must exceed to reach p .000833 ([null.md](null.md)). It comes from shuffles
only and was computed after the control, to explain it. It decides nothing.

## Why it failed

The planted size is too small for these classes. 11 of the 12 need more than +.03 to pass, so a drift of
that size sits below their threshold. `l/r` needs .0241, too close to +.03 to pass 18 times in 20.

For comparison, T1607's three pairs had D of +.034 to +.057 in GC2a.

## The amendment

The plan moved p from 1,000 to 10,000 shuffles, approved and recorded 2026-12-23 09:33 PST, before any
position was computed. At 1,000 shuffles Holm at .01 cannot pass any class once 11 or more are decidable.
In the event, neither reading reaches 3 decidable classes, so the amendment changes no conclusion.

## What the plan got wrong

- **No power screen.** T1607's plan checked each planted size against the null before running. This one
  did not, so a plant most classes could not see went to the control.
- **Planted means miss the target.** The move probability is set on 200 copies and the gate uses 20
  others. Their mean D runs from +.0251 (`ch/k`) to +.0416 (`l/o`), 16% under to 39% over +.03. The same
  happened in T1607. No class reached its bar through a high mean.
- **Scoring after a failed control.** The plan gives a GC2a value to any class decidable under a reading,
  which would include `d/e` and `l/r` as written. The task's instructions stop the scored part when the
  control fails. They were not computed, and neither was IT2a.

| Reading of the last point | GC2a D for `d/e`, `l/r` | IT2a | Verdict as written |
|---|---|---|---|
| The plan | computed | computed | undecided |
| The instructions, followed | not computed | not computed | undecided |

## What this leaves

- The GC2a and IT2a D values for these classes are still unseen, so a better-powered test can still fix
  its rule first. Their null widths are now known.
- A new test would need a different rule, such as a larger planted size or classes pooled. That is a new
  bar, so it belongs in a new task.

## Departures from T1607

As listed in the plan. `scripts/t1619.py` imports `scripts/t1600.py`, sets the seed, file list, plant
family and shuffle count at run time, and has its own drivers. `scripts/t1600.py` and `scripts/t1607.py`
are unedited. `score` was never run, so that driver is untested on the data.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library, at most 2 processes. `<dl>` is the
download folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1619.py check` | 0 |
| `python3.14 -B -s scripts/t1619.py pairs <dl>` | 0 |
| `bash scripts/t1619_run.sh control <dl> <scratch>` | 0 |
| `bash scripts/t1619_run.sh pairs <dl> <scratch>` | 0 |
| `bash scripts/t1619_after.sh <dl> <scratch>` | 0 |

`t1619_run.sh` makes a phase under `PYTHONHASHSEED` 0 and 1 and compares them. `t1619_after.sh` does the
same for the null widths and draws the graph twice. All comparisons are byte-identical.
