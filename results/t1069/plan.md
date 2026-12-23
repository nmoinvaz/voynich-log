# T1069 plan: replay of T510

Written before any replay run. Only timing output had been produced.

## Rule

The issue's rule (#672), unchanged. Supported if every decisive number in the replayed scope reproduces exactly or
the files are byte-identical. Refuted if a decisive number differs. Undecided if a script cannot run.

## Scope

Full replay, no subset: k 0, .25, .5, .75, 1 on A, k 0 and the chosen k on B, seeds 455-459, then the graph.
This covers every number in `results/t510/` and in row F576.

## Time

One walk run takes 1.9 s on A and 2.9 s on B (setup 5 s). The 35 runs should take about 2 minutes on one worker.

## Commands

Worktree `~/Source/voynich-log-wt/replay/t1069` (origin/main 8dfe3805). Research checkout `~/Source/voynich-research`
(816e49d8). Data `~/Source/voynich-log/dl`. Python 3.14.7 with numpy, `-I -B`, `nice -n 10`, 30-minute cap per step.

    bash scripts/t1069_run.sh SCRATCH

which runs, unchanged:

    t1069_one_worker.py t510_suffix_chart.py RESEARCH DL/bible SCRATCH/work DL results/t1069/replay/t510
    t510_graph.py results/t1069/replay/t510

`t510_suffix_chart.py` asks for 2 workers; the wrapper gives it 1. `results/t1069/replay/t501` is a link to the
committed `results/t501`, which both scripts read. `results/t510/` is not written.
