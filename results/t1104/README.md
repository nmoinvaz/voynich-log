# T1104 · Does T765 reproduce on a replay of its own scripts?

**Supported.** T765's scripts, rerun unchanged, rebuild all six of its output files
byte for byte. All 226 JSON values and all 33 rows of hand-written numbers from
T765's README and F857 match. F857 stands as logged.

The full replay ran with no subset in under a minute. [Plan](plan.md) ·
[Every JSON value side by side](compare.csv) · [Run log](run.log) ·
[Replayed graph](replay/t765.svg)

No replayed file is over 100 kB, so all are committed and there is no `texts.sha256`.

## Files

| File | Bytes compare | Numbers | Differing |
|---|---|---:|---:|
| `gate_ZL3b.json` | identical | 24 | 0 |
| `gate_IT2a.json` | identical | 24 | 0 |
| `score_ZL3b.json` | identical | 89 | 0 |
| `score_IT2a.json` | identical | 89 | 0 |
| `t765.md` | identical | - | - |
| `t765.svg` | identical | - | - |

## Numbers written by hand

| Source | Value | T765 states | Replay | Same |
|---|---|---|---|---|
| README, F857 | ZL A excess | -.020 | -.020 | yes |
| README, F857 | ZL A p | .87 | .87 | yes |
| README, F857 | ZL B excess | +.011 | +.011 | yes |
| README, F857 | ZL B p | .26 | .26 | yes |
| README table | ZL3b A pairs, excess, interval, p | 1323, -.020, -.055 to +.015, .87 | 1323, -.020, -.055 to +.015, .87 | yes |
| README table | ZL3b B pairs, excess, interval, p | 1988, +.011, -.027 to +.045, .26 | 1988, +.011, -.027 to +.045, .26 | yes |
| README table | IT2a A pairs, excess, interval, p | 1304, +.003, -.025 to +.035, .42 | 1304, +.003, -.025 to +.035, .42 | yes |
| README table | IT2a B pairs, excess, interval, p | 1973, +.034, -.003 to +.069, .023 | 1973, +.034, -.003 to +.069, .023 | yes |
| F857 | IT2a B excess (p) | +.034 (.023) | +.034 (.023) | yes |
| README | both ZL intervals stop short of +.05 | True | True | yes |
| README, F857 | ZL3b A plants detected | 20/20 | 20/20 | yes |
| README, F857 | ZL3b B plants detected | 19/20 | 19/20 | yes |
| README | IT2a A plants detected | 19/20 | 19/20 | yes |
| README | IT2a B plants detected | 19/20 | 19/20 | yes |
| README | excess needed, ZL A and B | +.029, +.029 | +.029, +.029 | yes |
| README | 92 ZL (IT2a 27) pairs differ as written | 92, 27 | 92, 27 | yes |
| README | as written: ZL A p, ZL B p, IT2a B p | .62, .33, .019 | .62, .33, .019 | yes |
| README | two classes held: IT2a B | +.025 (.031) | +.025 (.031) | yes |
| README | second class, ZL B: O/E, same, expected, p | 1.06, 472, 445.7, .010 | 1.06, 472, 445.7, .010 | yes |
| F857 | second class, ZL B: O/E, p | 1.06, .010 | 1.06, .010 | yes |
| README | second class, IT2a B: O/E, p | 1.05, .040 | 1.05, .040 | yes |
| README | mutual information p, ZL B and IT2a B | .035, .26 | .035, .26 | yes |
| README | second class in A: no p below .05 | True | True | yes |
| README | page held only: ZL A, IT2a A excess | -.087, -.058 | -.087, -.058 | yes |
| README | page held only: both A intervals below 0 | True | True | yes |
| README | ZL A openers with no different partner (a third) | 33% | 33% | yes |
| README | ZL B openers with no different partner (a sixth) | 16% | 16% | yes |
| README | ZL A pairs whose upper line starts a paragraph | 18% | 18% | yes |
| README | ZL B pairs whose upper line starts a paragraph | 24% | 24% | yes |
| README | B excess, IT2a minus ZL | .023 | .023 | yes |
| README, F857 | verdict ZL, IT2a | first glyph only, mixed | first glyph only, mixed | yes |
| README, F857 | gate files at d9a5131b equal the replay | True | True | yes |
| README, F857 | no score file at d9a5131b | True | True | yes |

33 of 33 rows match.

## Commands

From the worktree root, run by `scripts/t1104_run.sh`.

| Command | Exit | Time |
|---|---:|---:|
| `scripts/t765_run.sh fixture results/t1104/replay` | 0 | 1 s |
| `... fixture results/t1104/replay --mutate=para` (must fail) | 1 | <1 s |
| `... fixture results/t1104/replay --mutate=class` (must fail) | 1 | <1 s |
| `... fixture results/t1104/replay --mutate=cut` (must fail) | 1 | <1 s |
| `scripts/t765_run.sh gate results/t1104/replay` | 0 | 5 s |
| `scripts/t765_run.sh score results/t1104/replay` | 0 | 28 s |
| `scripts/t765_run.sh report results/t1104/replay` | 0 | <1 s |
| `nice -n 10 uv run -q --no-project --python python3.14 python -I -B scripts/t1104_graph.py` | 0 | <1 s |

The comparison, also exit 0:

```sh
nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B scripts/t1104_compare.py \
    ~/Source/voynich-research ~/Source/voynich-log/dl/bible ~/Source/voynich-log/dl
```

## Copies and helpers

No T765 script was changed. `scripts/t1104_graph.py` is `t765_graph.py` with one line
changed, so it reads and writes `results/t1104/replay`. `t1104_run.sh`,
`t1104_time.py` and `t1104_compare.py` are helpers.

## Limits

- T765's README reports a check by a separate parser and rank correlation. That code
  was not committed, so it was not rerun.
- F857 also cites T819's binomial plant (18 and 19 of 20). That is T819's number and
  outside this replay.
- The replay runs the same code on the same kind of machine (the graph's host footnote
  matches). It shows the numbers reproduce, not that the method is right.
