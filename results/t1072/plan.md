# T1072 plan: replay T505 on its own committed scripts

Written before any replay output was seen.

## Commands

`scripts/t1072_run.sh` runs these from `~/Source/voynich-research`, each as `nice -n 10 python3.14 -I -B`.
`W` is this worktree, `D` is `~/Source/voynich-log/dl`, `OUT` is `W/results/t1072/replay/t505`.

    W/scripts/t505_word_chart.py . D/bible W/scripts D OUT > OUT/t505.log 2>&1
    W/scripts/t505_diag.py TREE > OUT/t505_diag.log 2>&1
    W/scripts/t505_graph.py OUT > OUT/../t505_graph.stdout 2>&1

The arguments follow the README's run line and each script's usage string. Seeds (455-459, chart seed
`t505-chart-5050`) are fixed inside the scripts.

## Path fixes, none to old scripts

- `OUT/../t501` is a link to `results/t501` (the scripts read T501's texts and JSON there). Not committed.
- `TREE` is a temporary folder with links `scripts`, `results/t501` and `results/t505 -> OUT`, so that
  `t505_diag.py` reads the replayed texts, not T505's.

## Processes

`t505_word_chart.py` opens its own pool of 2 workers. No worker limit is needed.

## Run time

`scripts/t1072_time.py` (prints seconds only) measured setup 2.2 s, one A run 1.0 s, one B run 1.7 s.
The script makes 35 runs (10 controls, 20 grid runs on A, 5 on B), so about 1 minute in all. The full
replay is run; no subset.

## Comparison and verdict

- `cmp` every file in `results/t505/` against the replay: 10 texts, `t505.json`, `t505.md`, `t505.log`,
  `t505_diag.log`, `t505.svg`. `plan.md` is not an output.
- `t505.svg` carries the host's name in its footnote, so only that line may differ.
- Check every number in F573 and in `t505.md`'s prose against the replayed files.
- Verdict by the issue's rule: supported if every decisive number reproduces or files are byte-identical,
  refuted if a decisive number differs, undecided if a script cannot run.
