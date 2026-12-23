# T1073 plan: replay T513 (issue #676)

Written before any replay run.

## Commands

From a worktree of origin/main (830b4dcf):

    sh scripts/t1073_replay.sh OUTDIR

which runs, with the committed T513 scripts unchanged:

    python -I -B scripts/t1073_run.py scripts/t513_core_chart.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible OUTDIR/work ~/Source/voynich-log/dl OUTDIR/t513
    python -I -B scripts/t513_graph.py OUTDIR/t513

- Python is `nice -n 10 uv run -q --no-project --with numpy python`. One process at a time.
- `t1073_run.py` only holds the script's two-worker pool to one worker.
- `OUTDIR/t501` and `OUTDIR/t510` are links to the committed results the controls and the graph read.
- Seeds and grid are the script's own: A 455-459, B 5130-5134, k 0, .25, .5, .75, 1.
- T513's result file states no command line. The arguments follow the script's usage line.

## Time

One step, `scripts/t1073_time.py`, at a load average of 170 to 200. Only times were printed.

| Step | Wall s | CPU s |
|---|---:|---:|
| setup | 107 | 7.2 |
| one walk, A | 51 | 3.2 |
| one walk, B | 25 | 4.0 |

The replay has 70 walks and about 6 CPU minutes. Expected wall time is 30 to 60 minutes. The full replay is run, with no
subset. The cap is 3 hours.

## Comparison

- Each of the 25 files in results/t513 other than plan.md is compared byte for byte with its replay.
- Every number in t513.md and in the F618 row is checked against the replayed t513.md and t513.json.
- The svg footnote holds the machine's specs, so a footnote-only difference there is not decisive.

## Verdict

The issue's rule. Supported if every decisive number reproduces exactly or the files are byte-identical. Refuted if a
decisive number differs. Undecided if a script cannot run.
