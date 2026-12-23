# T1698 plan: does the run-length choice build up through the paragraph?

Issue #1302. A new test, not a recount. The glyph-pair twins' A share builds up with the glyphs written since
the paragraph began and resets at the next one (T1642, T1648, T1659, T1666). Run lengths lean by page (T1679,
T1687) and do not drift along the line (T1653). If the stroke-count habit is the same state that builds up
through a paragraph, the longer run grows or falls with the amount written. If run length is set per page
only, it does not move through the paragraph. GC2a decides. IT2a is exploratory. No decoding: positions of
words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

- T1639's twin lists with their mid-line token counts, and the verdicts of T1653 (pooled D +.0065, p .374),
  T1659 (glyph pairs: b_c +.0690, interval +.0398 to +.1023; b_g -.0109) and their READMEs.
- No run-length slope on any variable, in either file. No b_c, b_r or b_g of a twin, a class or the pool.
- One shuffled and planted copy of GC2a was fitted to time the code. Only the elapsed time (4.7 s for 2,000
  draws), its 158 pages and its 6,361 twin rows were looked at. The slopes were discarded.
- `scripts/t1698.py check` has run, on made-up data and the committed twin lists.

## Inputs

SHA-256 of the committed (LF) text.

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` (decides) | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` (exploratory) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t1698/t1639_pairs.json` (a copy of `results/t1639/pairs.json` on origin/main) | `44fddeafb9db5c3e6ba92f32096d1d5c5add9828f2a3d1e06c08edd74cb19dcb` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t1642.py` | `dadc7234b2fd484ce297a52f96296e670c7d71be8f3579213d3d2d9d01caf0a3` |
| `scripts/t1647.py` | `1c7325a1093a86233392f34f7f0c43f2dd03f0cc6d876fdd45fa3174d2d9d870` |

`scripts/t1698.py` imports `t1647` (and so `t1642`, `t1600`) unchanged. It sets the classes to `e` and `i`, the
seed to 1698, the bootstrap to 2,000 draws and the twin list to T1639's. The branch is based on T1659's, whose
`t1647.py` and `t1642.py` are not on origin/main; T1639's pairs are copied from origin/main.

## Units, twins and variables

T1659's, applied to T1639's twins.

- Loader: T1642's. Paragraphs run `<%>` to `<$>` over `P*` loci, scored lines have locator `@` or `+`, GC2a is
  read in EVA through T442's table, words with `?` or `!` are dropped, a scored line needs 4 or more kept
  words. A token is a mid-line word (not the first or last kept word). A glyph is `cth ckh cph cfh ch sh`,
  one `@nnn;` code or one character.
- Sample: paragraphs of 3 or more lines, on pages that have 2 or more of them (T1659's). The script stops
  unless every listed word's count over all paragraphs equals T1639's.
- Twins: T1639's committed lists, for each file its own: GC2a 12 `e` and 9 `i`, IT2a 12 `e` and 9 `i`. The
  longer form (one more `e` or `i` in one run) is A, the shorter B. `e` and `i` are pooled, each with its own
  intercept.
- Choice: all 21 twins, as T1653. `aiin` is the longer form of `ain` and the shorter of `aiiin`, so each of its
  tokens gives two rows, one A and one B. T1679 left `aiiin`/`aiin` out; that reading is reported, not deciding.
- Choice: the sample is T1642's, not T1653's all-lines sample, so that b_c is the slope T1659 defines. Twin
  tokens in it are fewer than T1639's counts; they are committed before any slope ([counts.md](counts.md)).
- Variables per row, as T1659: `r` the place on the line (index / (kept words - 1)), `c` the glyphs written
  since the paragraph began over the paragraph's total, `g` the glyphs since the page began over the page's
  total (over its paragraphs on the page that are in the sample).
- Fit: `t1647.fit`. A is 0 or 1. It is centred within twin, and b_r, b_c and b_g are fitted together with `r`,
  `c`, `g` centred within class, one slope pooled over both classes (and one per class for the class rows).
- Interval: pages resampled with replacement, 2,000 draws, `random.Random(1698)` made anew for every fit, the
  50th smallest and 50th largest slope (95%).

## Copies

T1659's `copy_of`: mid-line words shuffled within each line, lines within each paragraph, paragraphs within
each page. Counts, lengths and layout stay, and the order inside a paragraph goes. Plant: `t1647.plant` on `c`.
A and B labels are flipped within each twin so the chance of A rises by +.07 per unit of `c`. A row of a word
in two twins is flipped on its own. Seeds are strings `1698:<arm>:<k>` and `1698:<arm>:<k>:plant`. The arms are
`forecast_planted`, `forecast_null`, `planted` and `null`.

A copy has no habit but the planted one, so its unplanted b_c is near 0 by construction. The unplanted share
below measures how narrow the interval is, not whether the slope is biased.

## Gates, in order

1. **Counts** ([counts.md](counts.md)): twins, rows, pages and paragraph lengths from token counts only.
   Committed first. Fewer than 5 informative twins (both forms in the sample) in `e` or in `i`, in GC2a:
   **undecided**, and the score still runs for report.
2. **Forecast** ([forecast.md](forecast.md)), from counts alone, committed before any slope on the text.
   60 planted (+.07) and 60 unplanted copies of GC2a, fitted as above. Choice: 60 each, for run time.
   - Power: at least 97% of the planted copies (59 of 60) must have a b_c interval wholly above 0. Else stop
     with **control-failed**, and report the plant that would give 97% per copy,
     (1.96 + 1.8808) times the mean planted half-width over 1.96.
   - Refuted allowed: at least 80% of the unplanted copies (48 of 60) must have an interval within +/-.035
     (ends included). If fewer, a result that would read refuted reads **undecided**. This does not stop
     the run.
3. **Positive control**, one arm, scored before the manuscript: 20 planted copies (+.07). A copy passes with
   its b_c interval wholly above 0. At least 18 of 20, else **control-failed** and no slope of GC2a or IT2a
   is computed. An unplanted arm of 20 copies runs beside it and is reported, not deciding.

The forecast copies and the control copies have different seeds.

## Decision (GC2a, all lines, pooled)

Taken in this order.

| Condition | Verdict |
|---|---|
| a gate missed | control-failed |
| fewer than 5 informative twins in `e` or `i` | undecided |
| b_c interval excludes 0 (above or below) | supported: run lengths build up or fall through the paragraph |
| b_c interval within +/-.035 and the forecast allows it | refuted: set per page, no change in the paragraph |
| b_c interval within +/-.035 and the forecast does not | undecided |
| anything else | mixed |

Choice: the hypothesis says the longer runs "grow or fall", so an interval wholly below 0 is also supported.
The sign is reported. A bug, a hash mismatch or two runs that differ stops the task, and no bar changes
after a value is seen.

## Reported, not deciding

- `e` and `i` apart, with b_r, b_c and b_g and their intervals, all from GC2a and IT2a.
- Without each paragraph's first line (`c` and `g` keep their totals).
- Currier A and B pages, apart.
- GC2a with `aiiin`/`aiin` left out (20 twins, no word in two twins).
- IT2a, exploratory, with no control of its own.

## What this does not show

- Whether the pen or the reader's count of strokes sets a run. A faint or crowded line may be read short.
- A slope within +/-.035 does not exclude a smaller one. The interval's width is set by the forecast.
- A b_c above 0 here does not show the run state and the glyph-pair state are the same state.
- Copies reset the text's order, so a forecast built on them does not know about habits that the real
  paragraphs carry.

## Commands

Python 3.10, standard library, one process at below-normal priority (set inside the script). `<dl>` is the
download folder.

```
py -3.10 -B -s scripts/t1698.py check
py -3.10 -B -s scripts/t1698.py counts   <dl>
py -3.10 -B -s scripts/t1698.py forecast <dl>
py -3.10 -B -s scripts/t1698.py control  <dl>
py -3.10 -B -s scripts/t1698.py score    <dl>
bash scripts/t1698_repeat.sh <dl> <scratch>
```

Each phase is committed before the next. `t1698_repeat.sh` makes the counts, forecast and control again under
`PYTHONHASHSEED` 0 and the score under 0 to 4, and compares every file byte for byte (CRLF read as LF).
