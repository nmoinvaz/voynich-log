# T1617: fading line-start habit or steady change across the line?

Verdict: **control-failed.** The manuscript was not scored. No step or slope call is made for any pair, in IT2a (deciding) or ZL3b (exploratory).

Rule, units, parse, bars and seeds: `plan.md` (sha256 in `plan.sha256`, taken before the first run and checked after the last).
The plan is written and hashed but not committed or pushed: this sprite has no credentials.

## Positive control (the only values computed)

Within-line shuffled copies, 20 draws per kind, 1,000 line bootstraps each. Hits = draws classed as wanted (step for step, slope for slope, flat for none).

| Corpus | Pair | Planted step (bar 18) | Planted slope (bar 18) | None (bar 15) | Pair passes |
|---|---|---:|---:|---:|---|
| IT2a | ch/sh | 19 | **9** | 19 | no |
| IT2a | o/qo | 19 | **10** | **13** | no |
| IT2a | t/k | **16** | 20 | **14** | no |
| ZL3b | ch/sh | 19 | **12** | 19 | no |
| ZL3b | o/qo | **16** | **4** | **14** | no |
| ZL3b | t/k | 19 | 18 | **11** | no |

Bold = bar missed. Every pair misses at least one bar in both corpora, so the score stage marks all three pairs undecided and reports control-failed
(`score_IT2a.md`, `score_ZL3b.md` hold no manuscript value). Class counts and mean d1, d2 per kind: `control_IT2a.md`, `control_ZL3b.md`.

## Why the rule misses (read from control output only, no manuscript value)

* A planted slope is read as a step about half the time (IT2a ch/sh: 9 step, 9 slope, 2 flat). The late bin is two words a line, so d2 is noisy.
  The planted slope gives d1 +.037 and d2 +.029, and d2's interval often includes 0. At this size the rule cannot separate a .08 slope from a step.
* A null shuffle does not give d1 = d2 = 0. Mean d1 / d2 with nothing planted, IT2a: o/qo +.0096 / -.0134, t/k -.0116 / +.0137;
  ZL3b: o/qo +.0145 / -.0108, t/k -.0163 / +.0139. Pooling tokens across lines weights each line by its length and its A share:
  long lines fill the middle bin, short lines feed early and late. That biases both differences with no positional signal, and the
  flat class then fails (negative control: IT2a o/qo 13 and t/k 14, ZL3b o/qo 14 and t/k 11, of 20).
* Both flaws sit in the rule as fixed in the issue. No bar was changed.

## Commands and exit codes

From the worktree root: `nice -n 10 python3 -I -B scripts/t1617_line_start.py dl STAGE CORPUS [OUT]`.

| Command | Exit |
|---|---:|
| `... dl control IT2a` | 0 |
| `... dl control ZL3b` | 0 |
| `... dl score IT2a` | 0 |
| `... dl score ZL3b` | 0 |
| Repeat of all four into a scratch folder, `PYTHONHASHSEED=1` (first run unset) | 0, 0, 0, 0 |

About 100 s per corpus for the control. Across the two runs all eight output files are byte-identical (`cmp`). The script uses no set iteration.
Processes: 3 workers under nice 10.

## What the plan got wrong

* The negative-control bar (15 of 20) was added by me before running; the issue gave none. It is the bar that exposes the composition bias.
* The plan did not foresee that pooled shares carry a line-length composition term under a shuffle. Shares taken per line-length class and
  then averaged, or d measured against the shuffle mean, would remove it. Either is a new rule and needs its own plan and control before any scoring.
* Scope choice stands: pooled over all words of each form, no twin restriction, no twin-restricted run.

## Files

`scripts/t1617_line_start.py`; `results/t1617/{plan.md, plan.sha256, control_*.{json,md}, score_*.{json,md}, README.md}`.
