# T1068 plan: replay T507 on its own scripts

Written before the replay. Only the timing step has run; it printed two times and no result.

## Scope

Full replay, no subset. Seeds 455-459 (A), 460-464 (held-out B), the u grid and every control, as
`scripts/t507_coined.py` sets them.

## Expected run time

`scripts/t1068_time.py`: setup 7.4 s, one composed run (A, u = 0.4, seed 455) 1.7 s. `t507_coined.py` composes about
70 runs, so a few minutes at most on one worker. Far under 1 hour. Time cap: 1 hour.

## Commands

`scripts/t1068_run.sh <worktree>` runs these from `~/Source/voynich-research` (816e49d8), where
`D=~/Source/voynich-log/dl`, `T=$TMPDIR/t1068work`, `OUT=<worktree>/results/t1068/replay`:

```
py=env -u PYTHONPATH PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B
$py scripts/t1068_run.py scripts/t507_coined.py . $D/bible $T $D $OUT/t507 > $OUT/t507/t507.log 2>&1
$py scripts/t507_graph.py $OUT > $OUT/graph_table.md
```

- `-P -s -B`, not the runner's usual `-I`: the script asserts `PYTHONHASHSEED=0`, which `-I` ignores. No numpy.
- `t1068_run.py` holds the script's `Pool(2)` to one worker. No old script is patched.
- The script reads `t503` from beside its output folder. The wrapper links `$OUT/t503` to the committed
  `results/t503/`, which is only read. The link is not committed.

## Compare

- `cmp` every output file in `results/t507/` with its replay: 10 `.lines.jsonl`, 10 `.layout.json`, `t507.json`,
  `t507.md` (the script writes all but the appended Reading section), `t507.log`, `coined_u.svg`.
- Check every number in the F578 row against the replayed files.
- `coined_u.svg` has a host footnote, so a byte difference there is not decisive by itself; its plotted values are
  compared.

## Verdict

As filed in #671: supported if every decisive number reproduces exactly or files are byte-identical; refuted if a
decisive number differs; undecided if a script cannot run.
