# T1055 plan: replay T503 on its own scripts

Written before the replay. Only the timing step has run; it printed two times and no result.

## Scope

Full replay, no subset. Seeds 455-459, the r grid and every control, as `scripts/t503_sheet_common.py` sets them.

## Expected run time

`scripts/t1055_time.py` (2026-12-22, load average about 15): setup 2.2 s, one composed run (A, r = 0, seed 455) 0.7 s.
`t503_sheet_common.py` composes about 110 runs on its own 2-worker pool, so a few minutes at most. Far under 1 hour.

## Commands

`scripts/t1055_run.sh <worktree>` runs these from `~/Source/voynich-research`, where
`D=~/Source/voynich-log/dl`, `T=$TMPDIR/t1055work`, `OUT=<worktree>/results/t1055/replay`:

```
py=env -u PYTHONPATH PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B
$py scripts/t503_sheet_common.py . $D/bible $T $D $OUT/t503 > $OUT/t503/t503.log 2>&1
$py scripts/t503_quires.py . $D/bible $T $D $OUT/t503 > $OUT/t503/quires.md
$py scripts/t503_graph.py $OUT > $OUT/graph_table.md
```

- `-P -s -B`, not the runner's usual `-I`: the script asserts `PYTHONHASHSEED=0`, which `-I` ignores.
- The script reads `t467` and `t498` from beside its output folder. The wrapper links `$OUT/t467` and `$OUT/t498`
  to the committed `results/` folders, which are only read.
- No old script is patched. The pool size (2) is the script's own.

## Compare

- `cmp` every output file in `results/t503/` with its replay: 10 `.lines.jsonl`, `t503.json`, `t503.md`, `t503.log`,
  `quires.md`, `drift_miss_r.svg`. Count the numbers in each.
- Check every number in the F570 row against the replayed files.
- `drift_miss_r.svg` is a graph with a host footnote, and `scripts/data_graphs.py` has changed since T503. A byte
  difference there is not decisive by itself; its plotted values are compared.

## Verdict

As filed in #658: supported if every decisive number reproduces exactly or files are byte-identical; refuted if a
decisive number differs; undecided if a script cannot run.
