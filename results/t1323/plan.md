# T1323 plan: recount of T219 (issue #926)

Fixed before any count.

## Inputs

- `dl/ivtff/ZL3b-n.txt`, SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
- Python 3.10.0 standard library, one process, below-normal priority.
- Ledger at `9af67259`, solver at `73d38a1c` (built, not used).
- Published text read: `results/t219.md`, T219's task row, F217 and issue #926.
  `scripts/t219_core.py` is unread.

## Order

1. Push this plan.
2. Blind pass with the guessed conventions below. Commit and push its counts.
3. Read `scripts/t219_core.py`. Adopt its convention for every step the report and task row
   leave unstated. List each in `unstated.csv` with its measured effect.
4. Judge under the adopted reading.

## Blind guesses (steps the published text does not state)

- Text: P loci, pages by `$L`, `[a:b]` takes the first reading, `<!..>` removed,
  `.`, `,` and drawing gaps split words, words with anything but a-z dropped.
- Glyph unit: `cth ckh cph cfh ch sh`, else one letter.
- Pairs: neighbors within a line, after dropping words.
- MI: plug-in estimate in bits over (left, right) pairs.
- Baseline: mean MI after shuffling words within each page.
- Cut-down: strip the glyphs from both words of a pair. An empty form is its own value.
- Near copies: drop pairs whose whole words are within edit distance 1 in glyph units.

## Values

Deciding (14), by section A and B:

| Value | A | B |
|---|---:|---:|
| whole-word MI excess | +0.057 | +0.078 |
| first off ratio | 2.11 | 1.83 |
| last off ratio | 1.75 | 1.41 |
| both off ratio | 2.96 | 2.37 |
| first two off ratio | 2.76 | 1.95 |
| both off ratio, no near copies | 2.08 | 2.13 |
| first off ratio, no near copies | 1.67 | 1.73 |

Reported, not deciding: no-copy whole excess (.054, .079), last off (1.35, 1.31), first two off
(2.01, 1.57). Latin, model 3 and Timm are out of scope.

## Tolerance

- N = the reviewed code's shuffle count (read at step 3; the blind pass uses N = 20).
- For each value, draw at least 100 independent blocks of N shuffles with my own seeds.
- My value = the statistic over all my shuffles pooled.
- SE = standard deviation of the statistic across the blocks, so it is the Monte Carlo error of
  one N-shuffle estimate of that same value. Ratios use the block ratio.
- Tolerance = 3 SE. A published figure p with last-digit step u matches if my value is within
  3 SE of the interval [p - u/2, p + u/2]. Rows that need the rounding half-step are marked.
- Exact counts (words and pairs per section and arm) must equal those of the reviewed reading.
  The report states none, so they are compared with the reviewed code's own counts.

## Call

- supported: all 14 deciding values match, and both off minus first off is >= 0.3 in A and B,
  with and without near copies.
- refuted: a deciding value fails under the adopted reading, or the margin is under 0.3 in a
  section, with a concrete case.
- undecided: a check cannot run.

## Outputs

`scripts/t1323_recount.py`, `scripts/t1323_compare.py`, and in `results/t1323/`: `checks.csv`,
`unstated.csv`, `README.md`. Two runs must be byte-identical.
