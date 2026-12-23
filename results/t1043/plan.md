# T1043 plan: replay of T380

Written before any run of T380's script.

## Inputs

- Scripts: origin/main 7fafc4e1. T380's script and every local script it imports are unchanged since its result commit 9bf72b80 (`git diff --stat` is empty).
- Transcriptions: ~/Source/voynich-research at 816e49d, `voynich_20261028/data/{ZL3b-n,IT2a-n}.txt`.
- Bible: ~/Source/voynich-log/dl/bible/Latin.xml.
- Seed 380, 200 permutations and 100 matched samples are the script's own defaults.

## Commands

From ~/Source/voynich-research, $D = ~/Source/voynich-log/dl, $T = a scratch folder, $R = results/t1043/replay:

    nice -n 10 python3.14 -I -B $W/scripts/t380_reset_without_forms.py . $D/bible $T $D voynich_20261028/data/ZL3b-n.txt $R/t380_ZL3b-n.md > $R/zl.log 2>&1
    nice -n 10 python3.14 -I -B $W/scripts/t380_reset_without_forms.py . $D/bible $T $D voynich_20261028/data/IT2a-n.txt $R/t380_IT2a-n.md > $R/it.log 2>&1

Both run at once (2 processes), then a third run alone. All are wrapped by `scripts/t1043_run.sh`, started as `sh scripts/t1043_run.sh <worktree>`.

The third run is `scripts/t1043_raw.py`: the same IT2a-n command with each z value logged. F389 quotes IT2a's unmarked planted z as 2.98, and T380's files print only 3.0. Its report must match the plain IT2a-n replay byte for byte.

numpy is not needed. No old script is patched.

## Run time

`scripts/t1043_timing.py` printed only sizes and seconds: 0.128 s per permutation test on the 3,311 break pairs.
A transcription makes 1,616 tests, so at most 3.4 min. Three runs are about 10 min of one process.
This is under 1 hour, so the replay is full, with no subset.

## Compared

- `t380_ZL3b-n.md`, `t380_IT2a-n.md`, `zl.log`, `it.log`: byte for byte with results/t380/.
- `done.txt`: the same two exit lines, in any order.
- Every number in F389 (findings.csv) against the replayed tables.
