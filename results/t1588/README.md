# T1588: recount of T830's page-turn echo gates

Issue #1191. **Verdict: supported.** All 43 deciding rows of `checks.csv` pass. The spread-only plant is found in 0
of 1,000 copies in both readings, so the gate fails, no manuscript Delta is due and T830's `undecided` follows. The
flip and spread rates and Delta were not computed for output.

| Value | T830 | Recount |
|---|---:|---:|
| Flips, spreads, ZL3b | 92, 75 | 92, 75 |
| Flips, spreads, IT2a | 91, 75 | 91, 75 |
| Flip plant, both readings | 1,000 | 1,000 |
| Spread plant, both readings | 0 | 0 |
| Random labels called, ZL3b / IT2a | 34 / 24 | 35 / 25 |
| Random-label plants, range | 393 to 572 | 409 to 546 |
| Timm control, ZL3b / IT2a | 40 / 30 | 51 / 48 |
| Latin control | 11 | 15 |
| Latin flip plant | 839 | 853 |

Control rows follow the reviewed code. My plan's own reading also passes (`checks.csv`, `deciding` = no).

## Method

`plan.md` was committed before any count, the counts before any t830 script or log was opened. Standard library,
Python 3.14, `-I -B`, one process at `nice -n 10`, on macmini rather than the issue's surface-laptop-4.

The loader and the Latin cut were chosen against published T827 and T828 values only (`loader.csv`,
`latin_cut.csv`): 225 pairs, F 25, R 18 (IT2a 224, 24, 18); Latin 477 pairs, F 12, R 12. Timm then gave 2,692 pairs,
F 652, R 357 with no choice to make. After the code was read, its units, matches, eligibility and both control pools
equal mine one for one (`equal.csv`).

Departures from the plan:

- The loader needed a fifth choice the plan did not list: fRos is skipped. A note from an earlier recount, that an
  inherited line loader skips fRos, was already known to me. The published 225 pairs force the choice either way.
- `power20.csv` was added after the plan. It decides nothing.

## Commands

From the worktree: `zsh scripts/t1588_run.sh` (about 2 minutes).

| Step | First run | Second run |
|---|---:|---:|
| `t1588_select.py` | 0 | |
| `t1588_gates.py` | 0 | 0 |
| `t1588_check.py` | 0 | 0 |
| `cmp` of the nine CSVs and `check.log` | all 0 | |

`-I` leaves the hash seed random, and the two runs are byte-identical.

## Unstated steps

`unstated.csv` lists each step with its effect. None changes a gate outcome or the call.

## Text notes

- `results/t830/plan.md:41` names `scripts/t830_graph.py`. The repository has no such file.
- `findings.csv:918` (F917) quotes "393 to 572 of 1,000" without saying that these plants were added after the run.
  The script calls them a post-hoc diagnostic (`scripts/t830_turnkind.py:137`) and `plan.md` does not list them.
- F917's caveat says about 20 matches "cannot resolve a difference under about 20 points". The smallest difference
  that can reach p <= .05 is 11.8 points (ZL3b, 22 matches) or 12.1 (IT2a, 20), `power.csv`. The sentence holds for
  power: a 20-point random-label plant is found in 847 to 895 of 1,000 (`power20.csv`), a 12-point one in under 600.
- F917's reading that the real labels favor flips was not tested. It needs the manuscript Delta.

## Exposure

Read before the counts, beyond the issue's list: `results/t207_208.md`, `results/t795/plan.md` and `texts.json`, the
T207, T795, T808, T813 and T822 rows, and single lines a search printed from other tasks' files, among them item 12
of `results/t1114/plan.md` (a Latin cut by book). I did not remember T830's code. T830 imports
`t294_catchwords.one_edit` and numpy, and none of the modules the coordinator listed as already read.

Read after the counts were pushed: `scripts/t830_turnkind.py` and `scripts/t294_catchwords.py` whole, and T830's four
logs.
