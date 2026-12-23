# T1213 plan: replay T736

Fixed before any replayed count was read. Full replay, no subset.

## Commands

`scripts/t1213_t736_run.sh` is `scripts/t736_run.sh` with only S and OUT pointed at this worktree. It runs the unchanged `scripts/t736_groups.py` with Python 3.14, numpy, `PYTHONHASHSEED=0`, `-P -s -B` and nice -n 10, from the research checkout (`~/Source/voynich-research`, 816e49d8). One process at a time, in this order, with a 10-minute cap on the whole set:

    fixture
    inventory
    gate ZL3b
    gate IT2a
    score ZL3b
    score IT2a
    report

`results/t736/notes.md` is hand-written. It is copied into the replay folder before `report`, which appends it to `t736.md`.

The two planted faults named in the old plan (`--mutate=groups`, `--mutate=cut`) are rerun on `fixture` and must fail it.

Seeds are the script's own: 736 (groups, gate, null, bootstrap) and 721 (imported fixture).

## Run time

`fixture` took 0.5 s and `inventory` 0.7 s of wall time in a scratch folder (the inventory counts pairs and pages only and was checked for exit code and line count). The whole set is expected to take under 2 minutes.

## Comparison

Every file in `results/t736` against its replay, byte for byte, except `plan.md` and `notes.md` (hand-written). The numbers in `plan.md`, `notes.md` and findings row F824 are then checked against the replayed files. No solver and no drift statistic is involved.
