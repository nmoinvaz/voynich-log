## T1591: independent recount of T614

**Verdict: supported.** Every T614 and F712 number matches, both gates fall as logged, and the call is
control-failed. Under T614's conventions the recount gives the same rho and p for all 200 page shuffles and all
200 plants that T614 stored.

| Value | T614 / F712 | Recount | Tolerance | Recount before reading the code |
|---|---:|---:|---:|---:|
| control 1: share of p < .05 | 6.0% | 6.0% | 9.55 points | 4.5% |
| permuted rho SD | .23 | .2307 | .026 | .236 |
| permuted rho 95th pct | +.38 | +.382 | .094 | +.388 |
| control 2: share of p < .05 (bar 80%) | 49.5% | 49.5% | 20.05 points | 12.0% |
| planted median rho | +.40 | +.397 | .076 | +.230 |
| planted 5th pct | +.13 | +.129 | .126 | +.043 |
| planted 95th pct | +.58 | +.576 | .147 | +.438 |
| T600 plant, 1,000-word blocks, median | +.62 | +.624 | .104 | +.436 |
| hand 1 rho, 500-word blocks | -.14 | -.143 | .236 | +.009 |

All rows are in `checks.csv`. Draws compared one by one are in `beside.csv`; they decide nothing. No hand was
scored: hand 1's rho is computed only to check the F712 caveat.

### Before and after reading the code

The counts made from the report and rows alone (`blind/`, commit 0f3a1348) already failed control 2 and passed
control 1, so the call did not depend on the code. Four values missed by more than the tolerance: control 2's share,
the planted median, the planted 95th percentile and T600's +.62. The open steps are in `unstated.csv`.

The one worth noting is the plant. T600's plan says a hand-2 line "of the same word count". 21 of hand 1's 1,477
lines have no such line in hand 2, and the code takes the nearest count. Keeping those lines instead moves the
planted median from +.40 to +.17. Why so few lines move it that far was not examined. The planted share of p < .05
was not run for single reversed steps.

The loader as committed is the loader as run: `t130_133.py` and `vx.py` have not changed since before T614.

### Text slips

1. `results/t614/plan.md:1` says the plan was "fixed before any block is scored". F712's caveat says hand 1's rho
   (-.14) was seen in a smoke test before the plan. The plan does not mention it.
2. `results/t614/plan.md:58` and `scripts/t614_graph.py:16` give the A level as +.138. T600's plan and
   `t614_practice_perm.py` use T176's +.137.
3. `results/t600/plan.md:54` says "the same word count" and does not say what happens when none exists.

### Commands

Run from the repository root with Python 3.14, standard library, at most two processes at `nice -n 10`.

| Command | Exit |
|---|---:|
| `sh scripts/t1591_run.sh scripts/t1591_count.py results/t1591/blind` | 0 |
| `sh scripts/t1591_all.sh <scratch>` | 0 |
| `python3.14 -I -B scripts/t1591_check.py results/t1591/judged 2000 results/t1591/checks.csv reviewed` | 0 |
| `python3.14 -I -B scripts/t1591_beside.py` | 0 |

`t1591_all.sh` runs the judged recount twice and the earlier recount once more; `cmp` finds every JSON output
identical. No value depends on set or dict order. `blind/checks.csv` was written by the check script as committed
in 0f3a1348.

### Independence

- Before the counts were pushed, read: `results/t614/controls.md`, `results/t600/`, the T595, T600 and T614 rows,
  F712, the issue and the module docstring of `scripts/gates.py`. `results/t614/plan.md`, its JSON and logs were
  read after.
- T614's code imports `t130_133`, `vx` and `song_check`, which are on the list of code read in earlier tasks. Its
  text was not recalled. Notes from earlier tasks say that an inherited loader drops fRos and joins words across
  `<~>`, and mention a cleaner that keeps `?` words. The earlier counts read fRos, split at `<~>` and kept `?`
  words.
- The issue names surface-laptop-4 and Python 3.10. The coordinator assigned this Mac, with Python 3.14.
