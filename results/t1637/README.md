# T1637: does verse-per-line Latin drift as the Voynich does?

**Verdict: control-failed.** The planted drift reaches the Voynich's Q/k in 17 of 20 copies and the bar is 18. No text was scored. No D of any unshuffled Latin or Greek text was computed, so the question stays open.

Plan: `plan.md`, with three amendments recorded before any position was computed. Issue #1240.

![Q/k of each planted and unplanted CREMMA copy against the GC2a reference](control.svg)

## Deciding values

CREMMA lines, 17 classes, 9,185 mid-line twin tokens a copy, planted D +/-.0485 per class. Reference Q/k 8.0826.

| Value | Found | Bar | Met |
|---|---:|---|---|
| Planted copies reaching the reference | 17 of 20 | 18 or more | no |
| Unplanted copies reaching the reference | 0 of 20 | 1 or fewer | yes |

| Arm | Lowest Q/k | Median | Highest |
|---|---:|---:|---:|
| planted | 6.20 | 32.00 | 89.67 |
| unplanted | 0.38 | 0.88 | 2.61 |

The calibrated signed D reached +.0484 to +.0485 in all 17 classes (`control.md`).

## What the plan got wrong

**The forecast treated the classes as independent.** A forecast copy's D was the planted size plus shuffle noise. The plant runs all classes at once, and classes share letters and words, so moving one class's words shifts others.

Over the 20 planted copies, a class's signed D has an SD of .019 to .103 (from `control.json`). The shuffle SD of D is .011 to .022. Q/k therefore spread from 6.20 to 89.67, with a median of 32.00 against a forecast mean of 10.57. Most copies overshoot the reference and a few still miss it. "19 of 20" did not hold.

The result misses both the issue's bar of 18 and the 19 the size was chosen for.

A new test needs a plant whose D stays near its target in each copy, not only on average over copies.

**The amendment time.** `plan.md` first gave it as 10:20. Its commit, `c0f3e76f`, is stamped 10:18. `2b491998` corrected it before the control ran.

## Found before the control

These led to the amendments and come from type counts and line lengths alone (`classes.md`, `forecast.md`).

| Text | Eligible classes | Mid-line twin tokens |
|---|---:|---:|
| vulgate | 15 | 29,707 |
| regimen | 0 | 0 |
| pliny, poured | 3 | 3,409 |
| dioscorides (Greek), poured | 7 | 12,174 |
| cremma | 17 | 9,320 |

T373's pour could not be reused (`plan.md`, Texts).

## Commands

Python 3.14, standard library, at `nice -n 10`. `<dl>` is the repo's `dl` folder.

| Command | Exit | Note |
|---|---:|---|
| `python3.14 -B -s scripts/t1637.py check` | 0 | |
| `bash scripts/t1637_run.sh classes <dl> <scratch>` | 0 | seeds 0 and 1, byte-identical |
| `python3.14 -B -s scripts/t1637.py sdcheck <dl>` | 0 | run once |
| `bash scripts/t1637_run.sh forecast <dl> <scratch>` | 0 | seeds 0 and 1, byte-identical |
| `bash scripts/t1637_run.sh control <dl> <scratch>` | 0 | seeds 0 and 1, byte-identical |
| `python3.14 -B -s scripts/t1637_graph.py` | 0 | `control.svg` |

The `score` phase was not run.

One CREMMA subsample took 1.3 s for 200 shuffles, 64.8 s for 10,000 and .022 s for the exact SD.
