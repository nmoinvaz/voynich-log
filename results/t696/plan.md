# T696 plan (issue #299)

Question: does T618's solver give the same reading on another machine? T618's 12 arm solves were recounted, not rerun. Two cells are rerun here. The manuscript is never run.

Committed before the first solve.

## Cells

| Cell | Text | Stored row in results/t618/arms.jsonl |
|---|---|---|
| L seed 1 | T580 B seed 900 | `t580 L 1` |
| L+a seed 1 | T535 B seed 610 | `t535 La 1` |

Settings are T618's: 128 restarts x 1,000,000 moves, order 5, init noise 0.001, split share .1, Latin Bible model. The solver is built from origin/main 8c492007 with `cargo build --release`. The cells are run by `job` in `scripts/t618_solve.py`, unedited.

`scripts/t618_run.sh` cannot run two cells. Its phases run all 12 arm cells, and the arms phase asserts a control.json whose binary hashes include a pre-lattice `.main` binary. `run.py` here imports `t618_solve` and calls its `job` for the two cells and one control, with T618's environment and pool setup.

## Rule (the issue's)

Reproduced if both cells match their stored row in `accuracy` and `score`, to the printed digits. Printed digits means the full repr stored in arms.jsonl, so equality is exact. Otherwise not reproduced, with the binary's sha256 against T618's `new` binary (d8fc1fab54e88bfd7429f541286727ac1ae4538044e3634479df275f75956154).

Also shown, and not part of the rule: the other fields of each row, and the same two values rounded as T618's report printed them (accuracy 3 places, score 4 places).

## Control

T618's lattice path with the true splits on T580 seed 0 (`control_job("true")`) must read accuracy >= .98. If it fails, the machine or build is wrong and the cells are not read. T618's other controls need its pre-lattice `.main` binary and are quoted from results/t618/control.json, not rerun.

## Workers

3 processes at nice -n 10 (the control and both cells in parallel), on dh170. About 3 minutes per solve in T618.

## Outputs

`results/t696/`: plan.md, run.py, arms.jsonl, control.json, compare.md, run.log, done.txt.
