# T1219 · Replay of T753

**Supported.** T753's committed scripts reproduce every logged number on the
current data. `gate.md` and `tables.md` are byte-identical to T753's.

[Plan](plan.md) · [Replayed outputs](replay/)

## Files

| Replayed file | Compared with | Numbers in file | Result |
|---|---|---:|---|
| `gate.md` | `results/t753/gate.md` | 893 | byte-identical |
| `tables.md` | `results/t753/tables.md` | 181 | byte-identical |
| `t753.svg` | `results/t753/t753.svg` | | only the footnote host string differs |
| `t749_control.md` | `results/t749/control.md` | | byte-identical |
| `t749_tables.md` | `results/t749/tables.md` | | byte-identical |

The footnote reads `Apple M5, 32 GB, macOS 27.0.1` in T753 and
`Apple M5 Pro, 48 GB, macOS 27.2.1` here (line 81 of each SVG). It names the
host and is not a result.

No replayed file exceeds 100 kB, so all are committed and there is no
`texts.sha256`.

## Quoted numbers

| Source | Number | Logged | Replay | Match |
|---|---|---|---|---|
| README | odds, Focal reading, ZL | 4.59 [3.64, 5.96] | 4.59 [3.64, 5.96] | yes |
| README | odds, Focal reading, GC | 6.50 [5.31, 8.22] | 6.50 [5.31, 8.22] | yes |
| README | odds, IT2a in T753, ZL | 4.65 [3.69, 6.01] | 4.65 [3.69, 6.01] | yes |
| README | odds, IT2a in T753, GC | 6.43 [5.19, 8.16] | 6.43 [5.19, 8.16] | yes |
| README | odds, IT2a with both, ZL | 5.01 [3.95, 6.45] | 5.01 [3.95, 6.45] | yes |
| README | odds, IT2a with both, GC | 6.15 [4.94, 7.85] | 6.15 [4.94, 7.85] | yes |
| README | T749, ZL informative | 349 | 349 | yes |
| README | T749, GC informative | 452 | 452 | yes |
| README | T749, ZL detections | 20 | 20 | yes |
| README | T749, GC detections | 20 | 20 | yes |
| README | Length, ZL informative | 85 | 85 | yes |
| README | Length, GC informative | 126 | 126 | yes |
| README | Length, ZL detections | 9 | 9 | yes |
| README | Length, GC detections | 11 | 11 | yes |
| README | IT, ZL informative | 355 | 355 | yes |
| README | IT, GC informative | 451 | 451 | yes |
| README | IT, ZL detections | 19 | 19 | yes |
| README | IT, GC detections | 20 | 20 | yes |
| README | Combined, ZL informative | 89 | 89 | yes |
| README | Combined, GC informative | 137 | 137 | yes |
| README | Combined, ZL detections | 8 | 8 | yes |
| README | Combined, GC detections | 11 | 11 | yes |
| F845 | length detections and strata | in only 9 and 11 of 20 (85 and 126 informative strata) | in only 9 and 11 of 20 (85 and 126 informative strata) | yes |
| F845 | ZL IT2a odds | ZL odds 4.65, interval 3.69-6.01 | ZL odds 4.65, interval 3.69-6.01 | yes |
| F845 | GC IT2a odds | GC2a 6.43, 5.19-8.16 | GC2a 6.43, 5.19-8.16 | yes |
| F845 | IT2a gates | IT2a-lexicon gates 19 and 20 of 20 | IT2a-lexicon gates 19 and 20 of 20 | yes |
| F845 | combined gates | combined 8 and 11 of 20 | combined 8 and 11 of 20 | yes |

27 compared, 0 differ.

## Deliberate faults

Each of the seven stopped at the check the T753 README names.

| `--mutate=` | Exit | Error |
|---|---:|---|
| `length` | 1 | `ValueError: length bins` |
| `source` | 1 | `ValueError: outside dictionary` |
| `tie` | 1 | `ValueError: inclusive endpoint` |
| `local` | 1 | `ValueError: off-page counts` |
| `page` | 1 | `ValueError: bootstrap page weights` |
| `mass` | 1 | `ValueError: conditional probability` |
| `gate` | 1 | `ValueError: gate changed` |

## Commits F845 cites

`0a549c5f` and `19ffe540` exist on `origin/agent/t753-lexical-length`.
`19ffe540` holds `gate.md` and `plan.md`, both unchanged since, and no
observed odds. `scripts/t753_gaps.py` gained 38 lines after it and lost none.

## Commands

`sh scripts/t1219_run.sh` took 20 s. `D` is
`~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `t753_gaps.py D gate` | 0 |
| `t753_gaps.py D score` | 0 |
| `sh scripts/t1219_graph.sh` | 0 |
| `t749_gaps.py D --control` | 0 |
| `t749_gaps.py D` | 0 |
| `t753_gaps.py D score --mutate=...` (seven) | 1 each, as intended |
| `python3.14 -I -B scripts/t1219_compare.py` | 0 |

The first run of `t1219_compare.py` exited 1. It built two F845 interval
phrases wrongly. The replayed values were not at fault.

## Limits

The replay shares T753's code and data, so it cannot catch an error in either.
T753 used a Python virtual environment that this host lacks. The replay used
Python 3.14.10 with NumPy 2.5.5 and matched byte for byte.

No old script was edited. New files are `scripts/t1219_run.sh`,
`scripts/t1219_graph.sh` and `scripts/t1219_compare.py`.
