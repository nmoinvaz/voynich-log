# T1179 · Replay of T749

**supported.** T749's committed scripts reproduce `control.md`, `tables.md` and
`t749.svg` byte for byte, and every number in its README and in F842 matches.
No replayed file differs from the original.

[Issue 782](https://github.com/nmoinvaz/voynich-log/issues/782) · [Plan](plan.md), committed at a43fc09f before the run.
The full scope ran; no subset.

## Files

| File | Against `results/t749` | SHA-256 |
|---|---|---|
| replay/control.md | byte-identical | 6d46f1122c3aa9b72eb8cd6610b1623a06421c48fc8751eab528b3d024b46e8a |
| replay/tables.md | byte-identical | 4ea7cb8f0551f100c8aa10dbeb37a27f936a1eecc2e4859e31555e2ba74b2d02 |
| replay/t749.svg | byte-identical | 3ce44d5bff574de63037e34bf57d257328e6daf63f4c4278c0e6ed6931bfb3a7 |

## Commands and exit codes

One process at `nice -n 10`, one BLAS thread, Python 3.14.7 and NumPy 2.5.5
through `uv run -q --no-project --with numpy python -I -B` (`py` below).
The old run used a venv interpreter. The whole replay took 17 s.

```sh
gaps() { py scripts/t749_gaps.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
    scripts ~/Source/voynich-log/dl "$@"; }
gaps --control > results/t1179/replay/control.md
gaps > results/t1179/replay/tables.md
py scripts/t1179_t749_graph.py
gaps --control --mutate=NAME
```

| Command | Exit | Stops at |
|---|---:|---|
| control | 0 | |
| tables | 0 | |
| graph | 0 | |
| mutate=mass | 1 | conditional probability |
| mutate=odds | 1 | known MH odds |
| mutate=page | 1 | bootstrap page weights |
| mutate=edge | 1 | decision cutoffs |
| mutate=chain | 1 | chain and drawing |
| mutate=local | 1 | off-page counts |

The six mutations are meant to fail, each at its own check.

`scripts/t1179_t749_graph.py` is a sed copy of `t749_graph.py`. Its only change
is the root, `results/t749` to `results/t1179/replay`. No old script or result
was changed. No solver or multiprocessing pool was used.

## Compared numbers

The byte comparison covers every number in the old gate and tables.
The rows below check the rounded figures in the README and F842 against the
replayed tables. The graph reads the same tables.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| All, ZL odds (README:13) | 4.59 [3.64, 5.96] | 4.59 [3.64, 5.96] | yes |
| All, GC odds (README:13) | 6.50 [5.31, 8.22] | 6.50 [5.31, 8.22] | yes |
| Both pieces attested, ZL odds (README:14) | 4.82 [3.79, 6.29] | 4.82 [3.79, 6.29] | yes |
| Both pieces attested, GC odds (README:14) | 5.98 [4.80, 7.58] | 5.98 [4.80, 7.58] | yes |
| Section A, ZL odds (README:15) | 4.16 [2.69, 6.96] | 4.16 [2.69, 6.96] | yes |
| Section A, GC odds (README:15) | 13.32 [7.58, 30.30] | 13.32 [7.58, 30.30] | yes |
| Section B, ZL odds (README:16) | 4.70 [3.59, 6.21] | 4.70 [3.59, 6.21] | yes |
| Section B, GC odds (README:16) | 5.77 [4.61, 7.32] | 5.77 [4.61, 7.32] | yes |
| o before gallows, ZL odds (README:17) | 4.10 [1.64, 18.99] | 4.10 [1.64, 18.99] | yes |
| o before gallows, GC odds (README:17) | 13.61 [5.94, 66.04] | 13.61 [5.94, 66.04] | yes |
| ZL common marks (README:30) | 564/1,124 | 564/1,124 | yes |
| ZL never marks (README:30) | 1,390/27,084 | 1,390/27,084 | yes |
| ZL informative strata (README:30) | 349 | 349 | yes |
| ZL informative pages (README:30) | 127 | 127 | yes |
| ZL gallows informative pages (README:30) | 22 | 22 | yes |
| GC common marks (README:31) | 885/1,929 | 885/1,929 | yes |
| GC never marks (README:31) | 858/27,765 | 858/27,765 | yes |
| GC informative strata (README:31) | 452 | 452 | yes |
| GC informative pages (README:31) | 126 | 126 | yes |
| GC gallows informative pages (README:31) | 28 | 28 | yes |
| 4.59 (F842) | 4.59 | 4.59 | yes |
| 3.64-5.96 (F842) | 3.64-5.96 | 3.64-5.96 | yes |
| 6.50 (F842) | 6.50 | 6.50 | yes |
| 5.31-8.22 (F842) | 5.31-8.22 | 5.31-8.22 | yes |
| 4.82 (F842) | 4.82 | 4.82 | yes |
| 5.98 (F842) | 5.98 | 5.98 | yes |
| A 4.16 and 13.32 (F842) | A 4.16 and 13.32 | A 4.16 and 13.32 | yes |
| B 4.70 and 5.77 (F842) | B 4.70 and 5.77 | B 4.70 and 5.77 | yes |
| o before gallows 4.10 and 13.61 (F842) | o before gallows 4.10 and 13.61 | o before gallows 4.10 and 13.61 | yes |
| 564/1,124 (F842) | 564/1,124 | 564/1,124 | yes |
| 1,390/27,084 (F842) | 1,390/27,084 | 1,390/27,084 | yes |
| 22 informative ZL pages (F842) | 22 informative ZL pages | 22 informative ZL pages | yes |
| 349 informative strata on 127 pages (F842) | 349 informative strata on 127 pages | 349 informative strata on 127 pages | yes |
| gate 20 of 20 in each reading (F842) | gate 20 of 20 | gate 20 of 20 | yes |

## Text

No rounding slip was found. STRUCTURE.md's "odds 4.6 and 6.5" also rounds correctly.

F842 says the counts and gate were committed at 77a81fae. That commit holds the
plan that specifies them. The gate output is in fd7bc5b9 and the estimates in
21bb34fa, in that order, on `agent/t749-lexical-gaps`; `main` holds them as one
commit, b86e8327. The T749 scripts and results at 21bb34fa equal those replayed.

## Limit

This is a rerun of the same code on the same data. It tests reproduction, not
the method or the lexical reading.
