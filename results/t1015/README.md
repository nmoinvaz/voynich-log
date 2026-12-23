# T1015: replay of T566

**supported**

Issue #618. Every number that T566's scripts write, and every checked number in F639, reproduces.

## Files

| Replayed against | Files | Result |
|---|---:|---|
| `results/t566/`: ten verdict texts and their layouts | 20 | byte-identical |
| `results/t566/`: controls.json, controls.md, recover.json, t566.json, t566.md, t566.svg | 6 | byte-identical |
| `results/t566/`: grid.json, hidden.json, verdict.json | 3 | equal once `seconds` (timing) is dropped |
| `results/t566/run.log` | 1 | equal up to line order, progress counter and seconds (one worker here, two there) |
| `agent/t566-kept-chart` at e786424: fit-grid and hidden texts and layouts | 14 | byte-identical |

`results/t566/plan.md` and `TEXTS.md` are not written by the scripts and were not compared.

## Numbers in F639

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| B edge excess over Voynich, k 4 / k 3 | 70% / 60% | 69.83% / 60.34% | yes |
| T565 edge excess, k 4 / k 3 (stored T565 results) | 51% / 44% | 50.62% / 44.25% | yes (t566.md:78 says 50%) |
| Seeds with Edge MI in band, B / A | 0/5 / 0/5 | 0/5 / 0/5 | yes |
| Seeds with R in band, B / A | 0/5 / 0/5 | 0/5 / 0/5 | yes |
| B types against Voynich | +14% | +13.7% | yes |
| A split share | 22% | 22.2% | yes |
| Median misses, B / A | 4 / 4 | 4 / 4 | yes |
| Picked k; verdict | 3; undecided | 3; undecided | yes |
| Edge excess k 3, B / A | +.153 / +.084 | +.1535 / +.0837 | yes |
| Edge excess Voynich, B / A | +.250 / +.138 | +.2495 / +.1384 | yes |
| R k 3, B / A | .085 / .045 | .0850 / .0447 | yes |
| Types k 3, B / A | 2,624 / 2,715 | 2,624 / 2,715 | yes |
| Split share k 3, B / A | 34.4 / 22.2% | 34.42 / 22.22% | yes |
| h2 chars k 3, B / A | 2.183 / 2.155 | 2.1833 / 2.1546 | yes |
| Near-repeat excess k 3, B / A | -1.2 / +0.2% | -1.15 / +0.17% | yes |
| Near-repeat excess Voynich, B / A | +29.4 / +24.9% | +29.37 / +24.91% | yes |
| Six tables: r2, T535 B seed 610 byte for byte | yes | yes | yes |
| Lowest reader, fit, hidden and verdict texts | 99.47% | 99.467% | yes (control text: 99.30%) |
| Hidden k 3 recovered, two candidates | yes | yes | yes |
| B seed 810 misses | edge, R, near, halves | edge, R, near, halves | yes |
| Classes calling alpha at k 3 | 3 of 5 | 3 of 5 (n, l, r) | yes |
| Cards on alpha at k 3 | 45 of 52 | 45 of 52 | yes |

## Text that disagrees with the data

None of these changes a number the rule rests on.

1. F639 and T565's figure at k 4: `results/t566/t566.md:78` says 50%, `findings.csv:640` says 51%. The stored T565
   fit gives 50.62%, so 51% is the right rounding. The 50% is a fixed string in `scripts/t566_report.py`.
2. `findings.csv:640` says r2 was chosen "among six such charts", meaning seeded random draws. Only five are
   (r1 to r5). The sixth, `abc`, is assigned by hand (`scripts/t466_unfitted.py`, `CHARTS`).
3. `findings.csv:640` says "reader >= 99.47%". That holds for the 17 scribe texts. The six-table control text
   reads at 99.30%, as `results/t566/controls.md` states.

## Not checked

- "y, the commonest ending", and the history of r2's selection on Voynich A (T466, T489). T566's scripts write no
  number for either.
- T565's and T535's numbers come from their stored results. Those tasks were not rerun.

## Commands

From the worktree root, all under `PYTHONHASHSEED=0 nice -n 10`, Python 3.14.5, no third-party packages:

    sh scripts/t1015_run.sh results/t1015/replay/t566 <scratch folder outside the repo>

| Step | Script | Exit |
|---|---|---:|
| controls | `scripts/t566_redrawn_chart.py` | 0 |
| grid | same | 0 |
| recover | same | 0 |
| verdict | same | 0 |
| report | `scripts/t566_report.py` | 0 |

`scripts/t1015_one_worker.py` runs the old script unchanged with its two-worker pool cut to one. No patched copy.
Revisions: voynich-research 816e49d8, voynich-log 225930e2.
