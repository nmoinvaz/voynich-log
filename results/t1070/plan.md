# T1070 plan: replay of T514

Written before any replay run. Only a timing run had been made (`scripts/t1070_time.py`, prints times only).

## Rule

The issue's rule (#673), unchanged. Supported if every decisive number in the replayed scope reproduces exactly or the
files are byte-identical. Refuted if a decisive number differs. Undecided if a script cannot run.

## Scope

Full replay, no subset: A and B, v 0, the whole A grid, held-out B, the runs past the grid, the graph, and the first
failed run with its diagnosis.

## Commands

    sh scripts/t1070_run.sh ~/Source/voynich-log-wt/replay/t1070

It runs from `~/Source/voynich-research` (816e49d). Every script runs as
`PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B`, with `R=~/Source/voynich-log/dl` and `O=results/t1070/replay`:

| Step | Command |
|---|---|
| pen_slips | `scripts/t514_pen_slips.py . $R/bible $TMPDIR/t1070work $R $O/t514` > `t514.log` |
| beyond | `scripts/t514_beyond.py . $R/bible $TMPDIR/t1070work $R $O/t514` |
| graph | `scripts/t514_graph.py $O` |
| diag_current | `scripts/t514_diag.py . $R/bible $TMPDIR/t1070work $R $O/t514` |
| prefix_pen_slips | `b8495298:scripts/t514_pen_slips.py`, same arguments, `$O/prefix/t514` > `failed_run.log` |
| prefix_diag | `b8495298:scripts/t514_diag.py`, same arguments, `$O/prefix/t514` > `diag.txt` |

`-I` is not used: the scripts assert that the environment is not ignored, to keep `PYTHONHASHSEED=0`. The plan of T514
states `-P -s -B`.

`results/t514/failed_run.*` and `diag.txt` came from the script before its fix, so they are compared with the two
prefix steps. Those scripts are taken from git unchanged into `$TMPDIR` and run with `PYTHONPATH=scripts` so that they
find their imports. `diag_current` has no original to compare with.

Each scoring script uses its own pool of 2 workers. The steps run one after another.

## Links

`$O/t503` and `$O/prefix/t503` link to `results/t503`, which the scripts read from beside their output folder. The
links are not committed. No old script is changed.

## Time

| Step measured | Time |
|---|---:|
| setup, layout A | 0.9 s |
| one base text | 0.9 s |
| one scored run | 1.0 s |

The full replay is about 130 scored runs and base texts, so about 3 min of one process. That is under the 1 h limit.

## What is compared

- Every file in `results/t514/` except `plan.md`, byte for byte, and number by number where bytes differ. `t514.md`
  ends with hand-written sections that no script writes.
- Findings row F580 and the T514 lines of `STRUCTURE.md`: each number against the replayed output.
- Decisive: the verdict, the controls, singletons, types, misses and legality per v on A and held-out B, the chosen v,
  the landing shares, the failed run's control result and illegal count, and the saved texts.
- Not decisive: the graph's host footnote and drawing style from the shared `data_graphs.py`, which changed after T514.

## Amendment after the first run

The first run's `prefix_diag` imported the fixed `t514_pen_slips`: `mx` puts its own folder first on the path, so
`PYTHONPATH=scripts` beat the pre-fix copy, and it reported 0 illegal slips. This is a wrapper error. All other outputs
of that run had been compared. `scripts/t1070_prefix.sh` now takes the whole `scripts/` tree of b8495298 and runs both
prefix steps from it, without `PYTHONPATH`. It replaces the two prefix rows above. No rule or comparison changes.
