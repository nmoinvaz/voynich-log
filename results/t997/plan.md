# T997 plan

Issue #600. Do our standard-library scripts run faster under PyPy 3.11 than under CPython 3.14 with
byte-identical outputs? Tooling benchmark. No manuscript statistic is read or judged.

Committed before PyPy is installed. The CPython times below come from one run of each step.

## The eight

Population: the Python files `scripts/t9xx_*` that import neither numpy nor scipy. A replay wrapper
(`t9xx_run.py`, `t9xx_one_worker.py`) counts as the script, with the wall time of the old script it
runs. Ranked by the wall time each task logged. Times come from different machines.

| # | script | runs | logged wall time | source |
|---:|---|---|---:|---|
| 1 | `t924_recount.py` | | 4 cells of about 300 s | `results/t924/README.md`, a sprite |
| 2 | `t920_recount.py` | | about 1,080 s | `results/t920/README.md` |
| 3 | `t980_run.py` | `t544_unit_spaces.py` | 706 s | `results/t980` |
| 4 | `t971_run.py` | `t543_own_model.py` | 506 s | `results/t971` |
| 5 | `t970_one_worker.py` | `t535_combined_edge.py` | about 480 s | `results/t970`, coordinator Mac |
| 6 | `t983_run.py` | `t580_soft_cap_run_on.py` | 472 s | `results/t983` |
| 7 | `t969_run.py` | `t533_edge_card.py` | at most 480 s | `results/t969`, commit times |
| 8 | `t986_run.py` | `t524_one_cipher.py` | 150 s | `results/t986` |

The next slowest file run took 49 s (`t955_recount.py --sweep`). Files with no logged time were
each run once. Table comparisons (`*_compare.py`, `*_extra.py`, `*_checks.py`) were not all timed.

Left out: T972 and T973 ran `t414_*.py` and `t335_left_to_right.py` directly, with no `t9xx` file
around them. Both ran for more than 150 s, and neither imported numpy in a 25 s trial. A reading
that counts any script run by a T900+ task would put them in place of some of rows 5 to 8.

## The steps

| script | step | one CPython run |
|---|---|---:|
| t920 | `t920_recount.py DL OUT`, the main run at its default 10,000 draws | 343 s |
| t924 | `t924_recount.py mc ZL3b-B V4`, one of the four cells, 10,000 draws | 33 s |
| t544 | `t997_step.py t544 OUT`: verdict texts, sections A and B, 5 seeds each | 51 s |
| t543 | `t997_step.py t543 OUT`: Italian texts, A and B, 5 seeds each | 45 s |
| t535 | `t997_step.py t535 OUT`: full texts, A and B, 5 seeds each | 42 s |
| t533 | `t997_step.py t533 OUT`: verdict texts at h 0.4, A and B, 5 seeds each | 37 s |
| t580 | `t997_step.py t580 OUT`: verdict texts at x 0.25, p_h 0.05, A and B, 5 seeds each | 34 s |
| t524 | `t997_step.py t524 OUT`: texts and scores, A and B, 5 seeds each | 22 s |

`t997_step.py` imports the old script unchanged, repeats the setup its main block does, and calls its
own job functions for those seeds in one process. It writes the texts, layouts and a `result.json`.

## How they run

* `scripts/t997_bench.sh SCRATCH 3 NAME...` runs CPython then PyPy, three times each, on a throwaway
  `git archive` copy of the repo. Each run gets its own folder.
* Every output file, stdout included, is compared with `cmp` against the first CPython run. A script
  is byte-identical only if every PyPy file in all three runs matches. CPython runs 2 and 3 show
  whether CPython repeats itself.
* Time is the median of three wall times. Change is (PyPy - CPython) / CPython, as a signed percent.
* At most two benches at once, under `nice -n 10`.
* The whole bench is run a second time. The identity column must not change.

## Differences from the issue

* The flags are `-s -P -B`, not `-I -B`. `-I` ignores `PYTHONHASHSEED`, and the old generator scripts
  assert that it is honored. Each run gets an empty environment plus `HOME`, `PATH` and
  `PYTHONHASHSEED=0`. If PyPy lacks `-P`, both interpreters drop it.
* The six generator steps cover part of each task, not the whole replay. The whole replays would
  take hours at three runs per interpreter.

## Verdict

As in the issue. A script counts as faster only if byte-identical and at least 50% faster. Supported
if at least 5 of 8 do, refuted if fewer than 3 do, undecided otherwise.

## Profiles

cProfile under CPython on the three steps with the largest median CPython time. Top five functions by
cumulative time and one exact fix each. No old script is edited.
