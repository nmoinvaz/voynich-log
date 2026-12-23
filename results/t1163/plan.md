# T1163 plan: replay T631

Fixed before any T631 output was produced by this task.

## Commands

From the worktree root, `sh scripts/t1163_run.sh`. It runs these in order, one process, `nice -n 10`,
with `REPO=~/Source/voynich-research` and `DL=~/Source/voynich-log/dl`:

```sh
python3.14 -I -B scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL" --end               # end.md, exit 0
python3.14 -I -B scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL" --mutate=drop-plant # drop_plant.md, exit 1
python3.14 -I -B scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL"                     # t631.md, exit 1
python3.14 -I -B scripts/t631_diagnose.py "$REPO" "$DL/bible" scripts "$DL"                  # diagnosis.md, exit 0
```

Outputs go to `results/t1163/replay/`. The arguments and seeds are those of `results/t631/README.md`
and the scripts. No patched copy or wrapper around a script is needed.

Differences from the old commands:

- `python3.14` replaces `python3` (3.9.6 on this machine). Python 3.14.10.
- The drop-plant run's output is saved. The old task saved no copy.
- The unchanged main script checks the old `results/t631/end.md`, which it only reads.

No script imports numpy, `t156_161.py` or the solver, so no drift value or solver build applies.
Solver commit for the record: 73d38a1c.

## Time

`scripts/t1163_time.py` ran 25 of the 500 draws on one reading in 1.02 s and printed only seconds.
The 1000 draws of `--end` should take about 41 s. The other three steps have no resampling before
they stop. The full replay is far under 1 hour, so there is no subset.

## Inputs

| File in voynich_20261028/data | sha256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## What is compared

- `end.md`, `t631.md`, `diagnosis.md`: `cmp` against `results/t631/`, then every number.
- Every number in the `results/t631/README.md` table, including the two 0% rows from the drop-plant run.
- Every number in findings row F707, and the side claims in the README.

All of these are decisive. The verdict follows the issue: supported if every one reproduces (side
claims at the precision they are written), refuted if one differs, undecided if a script cannot run.
