# T1174 · Replay of T731

**supported.** `control.md`, `tables.md` and `t731.svg` replayed
byte-identical to `results/t731/`. Every number in F820 and in the T731
README matches. T731's result stands as logged: mixed, exploratory.

Full replay under the [plan](plan.md), no subset. 23 s wall time.
Research checkout 816e49d8, ledger 08e52c63, Python 3.14.7, NumPy 2.5.5
(the original used a local venv interpreter).

## Commands

From the worktree root. `R` is `results/t1174/replay`.

```sh
run() {
    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t731_match.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
```

| Command | Exit | Outcome |
|---|---:|---|
| `run fixture` | 0 | passed |
| `run control > $R/control.md` | 0 | byte-identical |
| `run score > $R/tables.md` | 0 | byte-identical |
| `run control --mutate=comma` | 1 | stopped at `last gap` |
| `run control --mutate=tie` | 1 | stopped at `ties and page selection` |
| `run control --mutate=edge` | 1 | stopped at `decision precedence` |
| `run control --mutate=prior` | 1 | stopped at `T727 mismatch` |
| `python -I -B scripts/t1174_t731_graph.py` | 0 | byte-identical SVG |
| `python -I -B scripts/t1174_compare.py` | 0 | tables below |

`scripts/t1174_t731_graph.py` is a sed copy of `t731_graph.py` with the
output folder changed. No other path fix, wrapper or script change.
The control run also rebuilds the T723 and T727 tables in memory and
stops unless they equal the committed ones.

## Findings row F820

| Number | Logged | Replayed | Match |
|---|---|---|---|
| ZL B all, D [interval] | +.460 [.151, .744] | +.460089 [.150584, .744121] | yes |
| GC2a B all | +.365 [.095, .628] | +.364801 [.094998, .627566] | yes |
| ZL elsewhere | +.353 | +.352874 | yes |
| GC2a elsewhere | +.595 | +.595296 | yes |
| ZL exact only | +.437 [.106, .815] | +.436977 [.106080, .815446] | yes |
| GC2a exact only | +.710 | +.710051 | yes |
| ZL adjacent | +.713 [.228, 1.245] | +.712812 [.228094, 1.245489] | yes |
| GC2a adjacent | -.164 [-.532, .214] | -.163565 [-.531741, .213717] | yes |
| Matched marked lines, ZL / GC2a | 188 / 214 | 188 / 214 | yes |
| Verdict | mixed | mixed | yes |

No disagreement between the text and the replayed values.

## Every table value

| File:line | Row | Logged | Replayed | Match |
|---|---|---|---|---|
| control.md:9 | Shift | 3, 3 | 3, 3 | yes |
| control.md:10 | Equal | 0, 0 | 0, 0 | yes |
| tables.md:9 | ZL3b-B All | 245, 39, 47, 141, 57, 55, 27, 15, 1.670, 8 | 245, 39, 47, 141, 57, 55, 27, 15, 1.670, 8 | yes |
| tables.md:10 | ZL3b-B Adjacent | 70, 39, 12, 44, 14, 36, 46, 5, 1.750, 8 | 70, 39, 12, 44, 14, 36, 46, 5, 1.750, 8 | yes |
| tables.md:11 | ZL3b-B Elsewhere | 175, 0, 35, 97, 43, 51, 31, 10, 1.636, 8 | 175, 0, 35, 97, 43, 51, 31, 10, 1.636, 8 | yes |
| tables.md:12 | GC2a-B All | 267, 48, 53, 161, 53, 65, 27, 39, 2.070, 10 | 267, 48, 53, 161, 53, 65, 27, 39, 2.070, 10 | yes |
| tables.md:13 | GC2a-B Adjacent | 78, 48, 13, 52, 13, 41, 51, 9, 2.615, 10 | 78, 48, 13, 52, 13, 41, 51, 9, 2.615, 10 | yes |
| tables.md:14 | GC2a-B Elsewhere | 189, 0, 40, 109, 40, 60, 32, 30, 1.832, 8 | 189, 0, 40, 109, 40, 60, 32, 30, 1.832, 8 | yes |
| tables.md:15 | ZL3b-A All | 77, 23, 3, 16, 58, 15, 18, 0, 1.737, 6 | 77, 23, 3, 16, 58, 15, 18, 0, 1.737, 6 | yes |
| tables.md:16 | ZL3b-A Adjacent | 28, 23, 1, 6, 21, 6, 27, 0, 1.857, 6 | 28, 23, 1, 6, 21, 6, 27, 0, 1.857, 6 | yes |
| tables.md:17 | ZL3b-A Elsewhere | 49, 0, 2, 10, 37, 10, 23, 0, 1.667, 4 | 49, 0, 2, 10, 37, 10, 23, 0, 1.667, 4 | yes |
| tables.md:18 | GC2a-A All | 78, 11, 4, 15, 59, 14, 21, 0, 1.842, 6 | 78, 11, 4, 15, 59, 14, 21, 0, 1.842, 6 | yes |
| tables.md:19 | GC2a-A Adjacent | 31, 11, 1, 7, 23, 7, 28, 0, 1.875, 6 | 31, 11, 1, 7, 23, 7, 28, 0, 1.875, 6 | yes |
| tables.md:20 | GC2a-A Elsewhere | 47, 0, 3, 8, 36, 9, 26, 0, 1.818, 5 | 47, 0, 3, 8, 36, 9, 26, 0, 1.818, 5 | yes |
| tables.md:26 | ZL3b-B All Nearest | 188, 35, +0.467596, +0.007506, +0.460089, +0.150584, +0.744121 | 188, 35, +0.467596, +0.007506, +0.460089, +0.150584, +0.744121 | yes |
| tables.md:27 | ZL3b-B All Exact | 47, 20, +0.573953, +0.136976, +0.436977, +0.106080, +0.815446 | 47, 20, +0.573953, +0.136976, +0.436977, +0.106080, +0.815446 | yes |
| tables.md:28 | ZL3b-B Adjacent Nearest | 56, 29, +0.773918, +0.061106, +0.712812, +0.228094, +1.245489 | 56, 29, +0.773918, +0.061106, +0.712812, +0.228094, +1.245489 | yes |
| tables.md:29 | ZL3b-B Adjacent Exact | 12, 9, +0.838678, +0.219913, +0.618765, +0.040229, +1.487833 | 12, 9, +0.838678, +0.219913, +0.618765, +0.040229, +1.487833 | yes |
| tables.md:30 | ZL3b-B Elsewhere Nearest | 132, 32, +0.337641, -0.015233, +0.352874, +0.047414, +0.611362 | 132, 32, +0.337641, -0.015233, +0.352874, +0.047414, +0.611362 | yes |
| tables.md:31 | ZL3b-B Elsewhere Exact | 35, 17, +0.483191, +0.108541, +0.374650, -0.034281, +0.790415 | 35, 17, +0.483191, +0.108541, +0.374650, -0.034281, +0.790415 | yes |
| tables.md:32 | GC2a-B All Nearest | 214, 36, +0.325882, -0.038919, +0.364801, +0.094998, +0.627566 | 214, 36, +0.325882, -0.038919, +0.364801, +0.094998, +0.627566 | yes |
| tables.md:33 | GC2a-B All Exact | 53, 24, +0.655676, -0.054375, +0.710051, +0.367604, +1.109658 | 53, 24, +0.655676, -0.054375, +0.710051, +0.367604, +1.109658 | yes |
| tables.md:34 | GC2a-B Adjacent Nearest | 65, 30, -0.208103, -0.044539, -0.163565, -0.531741, +0.213717 | 65, 30, -0.208103, -0.044539, -0.163565, -0.531741, +0.213717 | yes |
| tables.md:35 | GC2a-B Adjacent Exact | 13, 9, -0.078572, -0.041568, -0.037004, -0.855601, +0.936196 | 13, 9, -0.078572, -0.041568, -0.037004, -0.855601, +0.936196 | yes |
| tables.md:36 | GC2a-B Elsewhere Nearest | 149, 33, +0.558828, -0.036468, +0.595296, +0.317088, +0.867711 | 149, 33, +0.558828, -0.036468, +0.595296, +0.317088, +0.867711 | yes |
| tables.md:37 | GC2a-B Elsewhere Exact | 40, 21, +0.894307, -0.058537, +0.952844, +0.608992, +1.349477 | 40, 21, +0.894307, -0.058537, +0.952844, +0.608992, +1.349477 | yes |
| tables.md:38 | ZL3b-A All Nearest | 19, 15, +0.065959, +0.349893, -0.283934, -0.953849, +0.434062 | 19, 15, +0.065959, +0.349893, -0.283934, -0.953849, +0.434062 | yes |
| tables.md:39 | ZL3b-A All Exact | 3, 3, +0.082074, +0.234496, -0.152422, -2.251162, +1.477325 | 3, 3, +0.082074, +0.234496, -0.152422, -2.251162, +1.477325 | yes |
| tables.md:40 | ZL3b-A Adjacent Nearest | 7, 6, +0.539819, +0.113061, +0.426759, -0.395963, +0.979858 | 7, 6, +0.539819, +0.113061, +0.426759, -0.395963, +0.979858 | yes |
| tables.md:41 | ZL3b-A Adjacent Exact | 1, 1, +0.844186, -0.633139, +1.477325, +1.477325, +1.477325 | 1, 1, +0.844186, -0.633139, +1.477325, +1.477325, +1.477325 | yes |
| tables.md:42 | ZL3b-A Elsewhere Nearest | 12, 10, -0.210460, +0.488045, -0.698505, -1.484081, +0.226356 | 12, 10, -0.210460, +0.488045, -0.698505, -1.484081, +0.226356 | yes |
| tables.md:43 | ZL3b-A Elsewhere Exact | 2, 2, -0.298982, +0.668314, -0.967296, -2.251162, +0.316570 | 2, 2, -0.298982, +0.668314, -0.967296, -2.251162, +0.316570 | yes |
| tables.md:44 | GC2a-A All Nearest | 19, 14, +0.430857, +0.301791, +0.129066, -0.491486, +0.800729 | 19, 14, +0.430857, +0.301791, +0.129066, -0.491486, +0.800729 | yes |
| tables.md:45 | GC2a-A All Exact | 4, 4, +0.066226, -0.092716, +0.158942, -1.025178, +1.136437 | 4, 4, +0.066226, -0.092716, +0.158942, -1.025178, +1.136437 | yes |
| tables.md:46 | GC2a-A Adjacent Nearest | 8, 7, +0.541287, +0.231791, +0.309496, -0.390859, +0.867568 | 8, 7, +0.541287, +0.231791, +0.309496, -0.390859, +0.867568 | yes |
| tables.md:47 | GC2a-A Adjacent Exact | 1, 1, +0.741731, +0.264904, +0.476827, +0.476827, +0.476827 | 1, 1, +0.741731, +0.264904, +0.476827, +0.476827, +0.476827 | yes |
| tables.md:48 | GC2a-A Elsewhere Nearest | 11, 9, +0.350545, +0.352701, -0.002156, -0.892246, +1.031123 | 11, 9, +0.350545, +0.352701, -0.002156, -0.892246, +1.031123 | yes |
| tables.md:49 | GC2a-A Elsewhere Exact | 3, 3, -0.158942, -0.211923, +0.052981, -1.525846, +1.430481 | 3, 3, -0.158942, -0.211923, +0.052981, -1.525846, +1.430481 | yes |
| tables.md:55 | ZL3b-B deciding | mixed | mixed | yes |
| tables.md:56 | GC2a-B beside | mixed | mixed | yes |
| tables.md:57 | ZL3b-A beside | line-length artifact | line-length artifact | yes |
| tables.md:58 | GC2a-A beside | line-length artifact | line-length artifact | yes |

292 numbers compared, 0 rows differ.
