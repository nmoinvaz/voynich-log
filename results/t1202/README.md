# T1202: replay of T571

Issue #805. **Verdict: supported.** T571 reproduces exactly on its own committed scripts. No compared number differs.

The replay covers all of T571: the T535 control and all 60 arm texts (six y entries, A and B, seeds 840-844).

## Compared numbers

"Old" is what `results/t571/`, `ac2e4f5`, F645 or T571's plan states.

| Number | Old | Replay | Same |
|---|---|---|---|
| texts byte-identical to ac2e4f5 (of 120) | 120 | 120 | yes |
| texts byte-identical to results/t571 (of 12) | 12 | 12 | yes |
| t571.json differing values (of 1670, 1459 numeric) | 0 | 0 | yes |
| controls.md byte-identical | True | True | yes |
| t571.md byte-identical | True | True | yes |
| run.log sorted lines identical (130 lines) | True | True | yes |
| t571.svg lines differing outside the host footer | 0 | 0 | yes |
| F645 B edge, y to gamma1 | +0.240 | +0.240 | yes |
| F645 B edge, y to alpha | +0.166 | +0.166 | yes |
| F645 B edge, y to gamma2 | +0.163 | +0.163 | yes |
| F645 B edge, y to beta2 | +0.142 | +0.142 | yes |
| F645 B edge, y to beta3 | +0.130 | +0.130 | yes |
| F645 B edge, y to beta1 | +0.124 | +0.124 | yes |
| F645 B order | gamma1 alpha gamma2 beta2 beta3 beta1 | gamma1 alpha gamma2 beta2 beta3 beta1 | yes |
| F645 A order | gamma1 alpha gamma2 beta2 beta3 beta1 | gamma1 alpha gamma2 beta2 beta3 beta1 | yes |
| F645 A edge, highest | +0.121 | +0.121 | yes |
| F645 A edge, lowest | +0.065 | +0.065 | yes |
| F645 Voynich B edge | +0.250 | +0.250 | yes |
| F645 other tables, lowest share of gamma1 | 52% | 52% | yes |
| F645 other tables, highest share of gamma1 | 69% | 69% | yes |
| F645 alpha keeps | 69% | 69% | yes |
| F645 gamma2 keeps | 68% | 68% | yes |
| F645 rho B | +0.64 | +0.64 | yes |
| F645 verdict | undecided | undecided | yes |
| t571.md gamma1 minus gamma2, bits | 0.077 | 0.077 | yes |
| F645 B median misses, gamma1 | 1 | 1 | yes |
| F645 B median misses, the other five | 3 3 3 3 3 | 3 3 3 3 3 | yes |
| F645 reader, lowest of 60 | 99.17% | 99.17% | yes |
| F645 control byte-identical to T535 | both | both | yes |
| F645 alpha B seed 840 misses | edge R wordmi | edge R wordmi | yes |
| q openings, alpha (whole, first half, both of 46) | 16 3 19 46 | 16 3 19 46 | yes |
| q openings, beta1 (whole, first half, both of 46) | 1 2 3 46 | 1 2 3 46 | yes |
| q openings, beta2 (whole, first half, both of 46) | 1 3 4 46 | 1 3 4 46 | yes |
| q openings, beta3 (whole, first half, both of 46) | 0 3 3 46 | 0 3 3 46 | yes |
| q openings, gamma1 (whole, first half, both of 46) | 16 7 23 46 | 16 7 23 46 | yes |
| q openings, gamma2 (whole, first half, both of 46) | 1 1 2 46 | 1 1 2 46 | yes |
| F645 gamma2 openings with o, of 46 | 24 | 24 | yes |

## The one difference

`t571.svg` differs on one line, the footer that names the host: `Apple M5, 32 GB, macOS 27.0.1` before,
`Apple M5 Pro, 48 GB, macOS 27.2.1` now. The plan expected it.

## Commands

From the worktree root, on the macmini (Python 3.14.10).

| Command | Exit |
|---|---:|
| `PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B scripts/t550_budget.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible $PWD/scripts ~/Source/voynich-log/dl <scratch> ~/Source/voynich-log/dl time` (timing, before the plan) | 0 |
| `sh scripts/t1202_run.sh results/t1202/replay` (2 min 49 s) | 0 |
| - `scripts/t571_y_to_q.py`, output in `replay/run.log` | 0 |
| - `scripts/t571_report.py`, output in `replay/report.log` | 0 |
| `python3.14 -I -B scripts/t1202_compare.py results/t1202/replay ~/Source/voynich-research/voynich_20261028/controls/references/naibbe_tables.csv > results/t1202/compare.txt` | 0 |

## Notes

- T571's scripts ran unchanged, with no patched copy. `scripts/t1202_run.sh` only records the two commands.
- They ran with `-P -s -B`, their own usage line, not `-I`: the script asserts that `PYTHONHASHSEED=0` is read.
- No script on the path calls the solver. It was not built.
- The `lines.jsonl` texts are over 100 kB and are not committed. `replay/texts.sha256` lists all 120 text and layout files.
- Plan and revisions: `plan.md`. Full comparison output: `compare.txt` and `numbers.csv`.
