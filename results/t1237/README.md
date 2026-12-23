# T1237 · Does T804 reproduce on a replay of its own scripts?

**Verdict: supported.** `scripts/t804_audit.py`, unchanged, writes `items.csv` and `README.md` byte for byte
equal to T804's on the current ledger cut to T804's range (F705-F894). Every number in the F906 row follows
from the replayed table.

**The script does not run on the current ledger as it is.** 21 undecided findings were added above F894, and
its assert stops on them (exit 1, [run.log](run.log)). The cut was fixed in [plan.md](plan.md) and pushed
before any run. It is made by `scripts/t1237_run.sh`, not by changing the script.

## Arms

| Arm | Data | Exit | items.csv | README.md |
|---|---|---:|---|---|
| current | worktree as it is | 1 | not written | not written |
| scope (decisive) | current files, `findings.csv` cut after F894 | 0 | identical (35,360 B) | identical (27,959 B) |
| commit (check) | files from T804's commit 283a1136 | 0 | identical | identical |

The 55 result files the script reads are unchanged since 283a1136. `findings.csv` and `tasks.csv` have changed.

## F906 and T804 summary numbers

| Number | Logged | Replay | Match |
|---|---:|---:|---|
| Undecided findings, F705-F894 | 53 | 53 | yes |
| Findings in F705-F894 | 190 | 190 | yes |
| Gate failed (primary / primary or secondary) | 23 / 27 | 23 / 27 | yes |
| Between the bars | 15 / 20 | 15 / 20 | yes |
| Tests or readings split | 7 / 13 | 7 / 13 | yes |
| Control failed | 2 / 2 | 2 / 2 | yes |
| Other | 6 / 10 | 6 / 10 | yes |
| Decidable by another reading (yes / partly / no) | 0 / 6 / 47 | 0 / 6 / 47 | yes |
| Decidable by more units (yes / partly / no) | 4 / 2 / 47 | 4 / 2 / 47 | yes |
| Own-generated-text items that could gain units | F722, F728, F731, F742 | same | yes |
| Cheap reruns | F728, F731, F742 | same | yes |
| Verdicts that differ from the literal rule | F709, F793, F860 | same | yes |
| Rerun classes A / K / R / C / D / E | 10 / 6 / 7 / 24 / 3 / 3 | same | yes |
| Gate items by unit factor: <=1.5x, 1.5-3x, 3-10x, >10x, none | 4, 6, 7, 4, 2 | same | yes |

The class and gate rows rest on the byte comparison of `README.md`. [compare.md](compare.md) lists every
other compared number: 139 README lines (1,673 numbers) and each numeric cell of `items.csv` (1,911 numbers).

## Commands

From the worktree root, Python 3.14.10, `nice -n 10`, one process. The whole replay took 1.7 s.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1237_time.py .` | 0 |
| `bash scripts/t1237_run.sh SCRATCH` | 0 |
| in it: `t804_audit.py`, current arm | 1 |
| in it: `t804_audit.py`, scope arm | 0 |
| in it: `t804_audit.py`, commit arm | 0 |
| `python3.14 -I -B scripts/t1237_compare.py . > results/t1237/compare.md` | 0 |
| same on a copy with `.517` changed to `.518` in F706 | 1 |
| same on a copy with F706's cause changed to GATE | 1 |

The two faults show that the compare script sees a changed number and a changed count.

## Files

- `scripts/t1237_time.py`, `scripts/t1237_run.sh`, `scripts/t1237_compare.py`. No old script is patched.
- `results/t1237/replay/scope/`, `results/t1237/replay/commit/`. All under 100 kB.

## Limits

- The cause classes, deciding numbers and unit factors are typed into the script. The replay shows the
  outputs follow from it and that its anchor strings are still found. It does not recheck the classing.
- `plan.md` says the script reads 43 result files. The count is 55.
- No solver, seeds or sampling, so no solver was built.
