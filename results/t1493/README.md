# T1493: recount of T274 (F276)

**Verdict: supported.** All six Voynich B medians and the 82-page count match under the reviewed code's
convention. With 30 draws and `Random(1)`, my own code gives the six logged values exactly. The
reading follows, with two wording slips in F276 (below).

## Results

| Grouping | T274 | Replay, 30 draws | Recount, 2,000 draws | Tolerance | Pass |
|---|---:|---:|---:|---:|---|
| all B pages | 5.81 | 5.81 | 5.69 | 0.51 | pass |
| within quire | 3.89 | 3.89 | 3.89 | 0.37 | pass |
| within hand | 4.86 | 4.86 | 4.82 | 0.46 | pass |
| within section | 4.12 | 4.12 | 4.10 | 0.47 | pass |
| within quire x section | 3.96 | 3.96 | 3.92 | 0.43 | pass |
| within runs of 4 | 3.64 | 3.64 | 3.68 | 0.50 | pass |

The T250 and T273 rows are taken as printed, as the issue says.

The T253 B row in `second/checks.csv` does not decide. Its median and glyph e value match. Its "most
variable feature" row fails: glyph d (14.26) edges out glyph e (14.13) over 2,000 draws. The two are
tied within noise, and glyph e tops 42% of 20-draw resamples.

The committed loader gives the logged values, so no earlier loader was needed. No value depends on set
or dict order: features are picked from insertion-ordered counts.

## How the first pass differed

The first pass (`first/`, committed before any T274 code was read) gave 83 pages and 5.09, 1.74, 2.64,
1.99, 1.71, 1.49. The reports leave open which mean the between-page variance is taken about. The first
pass used the mean of all pages. The code uses each group's mean, which alone accounts for most of the
gap in the grouped values. Each open step is in `unstated.csv`, with the medians when that step alone is reverted to the
first-pass choice.

## Unstated steps

| Step | Reviewed code | Effect of the first-pass choice |
|---|---|---|
| variance center | group mean (`scripts/t253_pages.py:35`) | runs of 4: 3.68 -> 1.47 |
| feature list | 14, 8, 6, 8, 8, 10, length (`t253_pages.py:22-28`) | all: 5.69 -> 5.11 |
| glyph feature | share within each word (`t253_pages.py:22`) | all: 5.69 -> 6.08 |
| pages | `fRos` left out (`scripts/t130_133.py:13`) | 83 pages; runs of 4: 3.68 -> 3.37 |
| markup | `<~>` joins words, `'` drops a word (`t130_133.py:17-20`) | at most +0.06 |
| draws | 30, `Random(1)` per grouping (`scripts/t274_decompose.py:17`) | replay is exact |
| page order | ZL file order (`t274_decompose.py:26`) | folio-number order: 3.68 -> 3.70 |
| block start | first B page (`t274_decompose.py:38`) | four possible starts: 3.39-4.03 |

## Reading

Change from the all-pages value, in the recount:

| Grouping | Change | Change in the excess over 1 |
|---|---:|---:|
| quire | -32% | -38% |
| hand | -15% | -18% |
| section | -28% | -34% |
| quire x section | -31% | -38% |
| runs of 4 | -35% | -43% |

"Grouping explains about a third" holds for the stronger groupings. Pages still differ within blocks of
4 at about 3.7 times chance. That figure moves between 3.39 and 4.03 with where the blocks start
(`second/runs4_shift.csv`, exploratory).

## Text slips

1. `findings.csv:277` (F276): "grouping by quire, hand, section or quire x section explains about a
   third". Hand takes only 16% off (5.81 -> 4.86), or 20% of the excess over 1. The other three take
   29-33%.
2. `findings.csv:277` (F276): "pages still differ from their three nearest neighbors". The code compares
   each page with its block of 4 in the list of B pages (`scripts/t274_decompose.py:38`). Those are not
   always the nearest pages: one block is f57r, f66r, f66v, f75r. The last block has 2 pages
   (`second/blocks.csv`).

Also noted: `tasks.csv:275` says "B pages >= 30 words", but `fRos` (language B, 37 paragraph words) is
left out by the loader's page-name pattern (`scripts/t130_133.py:13`, `scripts/anomaly_map.py:16`).

## What was read, and when

- Before the first-pass counts were pushed: `results/t274.md`, `results/t253.md`,
  `results/t253_control.md`, the T274 and T253 rows, F276, the issue and the ZL3b header.
- Also before: the top of the repo `README.md` and a keyword search of `STRUCTURE.md`, for loader and
  header notes. Neither showed T274 code. The runner's earlier notes said `headers()` skips `fRos`; the
  first pass kept `fRos` anyway.
- The runner had read `vx.py`, `mx.py` and `anomaly_map.py` on earlier tasks, and T274 imports them.
  Their code was not recalled or consulted for the plan.
- After: `scripts/t274_decompose.py`, `t253_pages.py`, `t253_control.py`, and the loaders in
  `scorecard.py`, `vx.py`, `mx.py`, `t130_133.py`, `anomaly_map.py` and `song_check.py`.

An uncommitted draft of the second script showed the top feature's value in the glyph e check row. It
was fixed before any second-pass output was kept.

## Commands

Run on the Mac mini with `python3.14`, one process at `nice -n 10`. `DL` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1493_recount.py DL results/t1493/first` | 0 |
| `python3.14 -I -B scripts/t1493_second.py DL results/t1493/second` | 0 |
| `python3.14 -I -B scripts/t1493_order.py DL results/t1493/second` | 0 |
| the same three again into `<scratch>`, then `cmp` on every CSV | 0 |

Every CSV is byte-identical between the two runs.
