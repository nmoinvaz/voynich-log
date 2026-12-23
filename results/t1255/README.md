# T1255 · Replay of T1130

**supported.** Every number in the T1130 result file and in F1217 reproduces.
All six output CSVs are byte-identical to the committed ones. Full replay, no
subset. No replayed file differs.

## Files

| File in `results/t1130` | Regenerated copy in `replay/` |
|---|---|
| checks.csv | byte-identical |
| gate.csv | byte-identical |
| phases.csv | byte-identical |
| scores.csv | byte-identical |
| slots.csv | byte-identical |
| within.csv | byte-identical |

## Numbers

Source is the T1130 README, with F1217 where noted. ZL3b / IT2a for pairs.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| S | 34.250 / 32.125 | 34.25 / 32.125 | yes |
| Mean over rotations | 33.575 / 31.800 | 33.575 / 31.8 | yes |
| Upper p (also F1217) | .270 / .386 | 0.27 / 0.386 | yes |
| Power | .2692 / .2454 | .269199 / .245405 | yes |
| Power (F1217) | .269 / .245 | .269199 / .245405 | yes |
| Power bar | .8, both below | both False | yes |
| Call | untestable | untestable | yes |
| S without slot 1 | 29.000 / 29.625 | 29.0 / 29.625 | yes |
| Rotation mean without slot 1 | 30.3775 / 28.8225 | 30.3775 / 28.8225 | yes |
| Upper p without slot 1 | .793 / .346 | 0.793 / 0.346 | yes |
| 10+5 pairs | 6 | 6 | yes |
| 10+5 observed | 7.00 / 7.33 | 7.0 / 7.3333 | yes |
| 10+5 rotated | 6.88 / 7.32 | 6.8833 / 7.3167 | yes |
| 4+16+10 pairs | 1 | 1 | yes |
| 4+16+10 observed | 3.00 / 3.00 | 3.0 / 3.0 | yes |
| 4+16+10 rotated | 3.00 / 3.10 | 3.0 / 3.1 | yes |
| Slot 3 labels opening with o (also F1217) | 8 / 8 | 8 / 8 | yes |
| Slot 4 labels opening with o (also F1217) | 8 / 8 | 8 / 8 | yes |
| o-openings of 80 (also F1217) | 60 / 60 | 60 / 60 | yes |
| False call, plant | .037 | 0.037 | yes |
| False call, each real set | .049 | 0.049 / 0.049 | yes |
| Plant weighted call mass | .99915 | .999154 | yes |
| Phases enumerated | 1,000 | 1000 | yes |
| Gate (F1217: passes) | pass | exit 0 | yes |
| Unreadable opening slots | 0 | 8 known labels in every slot | yes |
| `--verify` (F1217) | exit 0 | exit 0 | yes |
| Mutation | exit 1 | exit 1 | yes |
| Solver revision | 73d38a1c | 73d38a1c | yes |

The maximum S of 60 follows from six pairs of ten slots.

## Commands

`py` is `nice -n 10 uv run -q --no-project python -I -B` (Python 3.14.7), with
`DATA=~/Source/voynich-log/dl`. Input hashes are in [plan.md](plan.md).

The script writes to `results/t1130` next to its parent folder. A byte-identical
copy was run from a scratch tree under /private/tmp/claude-501, and its CSVs
were copied to [replay/](replay/). The `--verify` and `--mutate` runs were made
in the worktree and write nothing.

| Where | Command | Exit |
|---|---|---:|
| scratch | `py scripts/t1130_recount.py --gate` | 0 |
| scratch | `py scripts/t1130_recount.py` | 0 |
| worktree | `py scripts/t1130_recount.py --gate --verify` | 0 |
| worktree | `py scripts/t1130_recount.py --verify` | 0 |
| worktree | `py scripts/t1130_recount.py --mutate` | 1 |

No script was changed or patched.

## Notes

- plan.md of this replay says seven CSV files. There are six.
- The T1130 README cites gate commit 1cc315c2. It is on `runs/i733-t1130`, not
  in main's history. Its plan.md, checks.csv and gate.csv are identical to the
  ones in main, and its script differs from the final one only by the scoring
  block added afterwards.
- The T1130 README's replay block holds an absolute home path in its `DATA`
  line. It was left as it is.
