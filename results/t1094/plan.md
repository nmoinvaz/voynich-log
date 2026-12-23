# T1094 plan: replay T660

Issue #697. Fixed before any replay output. Base origin/main 99be9b73, research checkout 816e49d8, solver 73d38a1c (not used).

## Command

```
perl -e 'alarm 3600; exec @ARGV' sh scripts/t1094_run.sh results/t1094/replay
```

It runs `t660_gallows.py` (repro, gc, report) and `t660_graph.py` unchanged, with T660's own seed, arguments and data (dl/ivtff), then the two deliberate errors the T660 plan keeps runnable (`--mutate=flag`, `--mutate=fixture`), which must exit nonzero. Python 3.14 with numpy, `-I` in place of T660's `-P`. T660 ran repro and gc in parallel; here one process at a time. No script uses a pool.

## Run time

Loading one section took 0.07 s and 200 shuffles 0.09 s. The full replay is expected under 15 minutes, so no subset.

## Comparison

Every number in results/t660 (t660.md, repro.json, gc.json, adapter_controls.md, logs, t660.svg) and in the F739 row. JSON and Markdown files by bytes; the SVG footnote names the host and may differ. "T647 found no earlier report" is a literature statement and is not replayed.
