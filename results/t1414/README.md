# T1414 · B one-off words, line width and transcription marks

**Recount supported.** All 53 deciding fields pass. No failing rows.
Both manuscript predictions remain **refuted**. High-scoring words
occur on lines with less excess width on average, and a slightly
smaller share of those words carry any of the three marks.

| Measure | High | Low | Difference or ratio | Report p | Recount p |
|---|---:|---:|---:|---:|---:|
| Mean excess in glyphs and spaces | −0.71 | +0.42 | −1.13 | .9400 | .9400 |
| Uncertain space | 29/404 | 126/1008 | 0.57 | .9996 | .9994 |
| Alternate reading | 24/404 | 40/1008 | 1.50 | .1032 | .0942 |
| Drawing gap | 20/404 | 27/1008 | 1.85 | .1906 | .1928 |
| Any of these | 68/404 | 183/1008 | 0.93 | .9162 | .9238 |

T338 compares 151 high lines with 333 low lines. The difference is
below the refutation bar of half a glyph. The printed control pass
at results/t338_339.md:12–14 is taken as given. T339 uses the union
of the marks. Its ratio is below 1.1. Neither call depends on the
simulation tolerance. No image measurements or word readings enter.

[Checks](checks.csv) gives each deciding value, source and tolerance.
Rate and width checks use the printed precision. The actual draw
count is 5000 per statistic (scripts/t338_339.py:15,58,107,112–113).
Each p allowance includes four standard errors of the difference and
half a printed unit per [plan](plan.md). No reviewed tail needs the
pooled boundary rule. [Summary](summary.csv) includes hits and sums.
The last column of checks.csv gives the deletion variant for comparison.

## Independent reconstruction

I wrote none of T337–T339. The plan was pushed at `aa8c991c`.
The toy checks were committed at `9f31cf4f` before scoring. I committed
the [first pass](blind/summary.csv) at `ba1b241c` before opening the
original code or its dependencies for this recount. I used the E1
ratios in results/nulls/e1_sides.md:3 and the task rules at
tasks.csv:338–340. The reviewed calculation uses independent code.
The reviewed source files in the table below are unchanged between
the logged report at `7781ac96` and the base at `9bf371ea`.

| Cumulative change | High tokens | Low tokens | High lines | Low lines | Any-mark ratio |
|---|---:|---:|---:|---:|---:|
| Blind | 404 | 1010 | 153 | 327 | .77 |
| Reviewed parse | 404 | 1010 | 153 | 327 | .77 |
| Separate tables and smoothing | 404 | 1010 | 164 | 323 | — |
| Opposite paragraph folds | 404 | 1010 | 151 | 333 | — |
| Reviewed score ties | 404 | 1008 | 151 | 333 | .93 |
| Delete brace contents instead | 396 | 987 | 149 | 324 | .94 |

Both loaders retain brace contents. Deletion is a sensitivity check.
Both blind and reviewed calls agree. The blind width difference also
rounds to −1.13 despite different line sets. The [stages](stages.csv)
count band changes against the blind pass by locus and zero-based
word index. After deletion, indices can shift. Dashes in this table
indicate uncomputed intermediate ratios.

[Cutoffs](cutoffs.csv) identifies all score ties. At f86v6.15 index 2,
f111v.11 index 4 and f112v.30 index 5, the median score is identical.
The strict low cutoff drops all three. A fixed half would retain the
first two. Only the second has an alternate reading. No line label
changes at this step. [Pools](pools.csv), [tokens](tokens.csv) and
[lines](lines.csv) give the denominators and individual decisions.

## Unstated steps and effects

[Machine-readable table](unstated.csv). The high-over-low priority
is explicit in tasks.csv:339. The report alone omits it.

| Step | Reviewed rule | Effect | Source |
|---|---|---|---|
| B sample | Use numeric panels marked $L=B and nonempty P loci. Keep the first alternative and lowercase words only. | 82 pages and 2466 lines. Same words and flags as the blind parse. | scripts/t338_339.py:21-37 |
| Braces | Both loaders retain letters between braces at logging and at review. | 2020 scored tokens. Deleting the contents gives 1979 and changes both group sizes. | scripts/t130_133.py:17-21 and scripts/t338_339.py:26-36,96-97 |
| Glyph and space units | Treat cth ckh cph cfh ch sh as single glyphs. Count one space per surviving boundary. | 10844 fewer glyphs across B than counting letters. A gap adds no extra width. | scripts/vx.py:74-75 and scripts/song_check.py:22 and scripts/t338_339.py:86 |
| Paragraphs | Start on page change or @ or `<%>` after filtering. Ignore end tags. | 478 paragraphs. The 285 with four or more lines give 1379 middle lines. | scripts/t325_oddity_screen.py:26-33 |
| One-off pool | Count glyph tuples across all B positions before restricting candidates to interiors. | 22996 tokens supply frequencies. A repeat at a line edge disqualifies an interior token. | scripts/nulls_class.py:14-18 and scripts/t338_339.py:43-48 |
| E1 tables | Train the reversed left conditional only when the second word is interior. Train the right only when the first is interior. Train the bridge on all adjacent pairs. | Three different empirical populations replace the blind common table. | scripts/nulls_screen.py:49-59 |
| E1 probabilities | Add half per response to each marginal and conditional separately. Use the table response vocabulary. An absent conditioning glyph gives zero log contribution. | With the preceding table change and no folding, 124 assignments change from blind. | scripts/nulls_mix.py:19-22 and scripts/nulls_hapax_explore.py:21-23 |
| E1 folds | Alternate B paragraphs globally. Estimate each score from the opposite parity. | 232 assignments differ from blind before changing the ties. High lines fall from 164 without folds to 151. | scripts/nulls_hapax_explore.py:15-23 and scripts/nulls_screen.py:51-52 |
| Score cuts | Include scores at the upper cutoff and exclude all median ties from low. | Both high ties enter. Three median ties stay out. Low loses two tokens versus a fixed half. No line label changes at this step. | scripts/t338_339.py:49-50 |
| Line selection | Take the median over every other interior line including unlabeled peers. Average the middle pair for even samples. Give mixed lines to high as specified in the task row. | 44 mixed lines count once. 895 unlabeled middle lines supply widths only. | scripts/t338_339.py:79-90 |
| Mark adjacency | Use an immediate comma and a colon alternative inside the word. Skip dots only to find a gap. Use all band tokens with no length filter. | The union gives 68 and 183 hits. Adding separate flag counts would double count 5 and 10 extra hits. | scripts/t338_339.py:26-37,98-102,110-113 |
| Statistic | Compare mean excess differences for lines and rate ratios for marks with a low-rate floor of 1e-9. | Both upper tails reduce to testing the high sum since group sizes and totals stay fixed. Only the union decides T339. | scripts/t338_339.py:67-74,107-115 |
| Permutation | Shuffle only selected labels within each page from their original order each draw. Count ties and add one to hits and draws. | 5000 draws per statistic. Seed 338 reproduces width. The source consumes control draws before flags. A fresh mark stream seeded 1414 gives all four tails within tolerance. | scripts/t338_339.py:15,53-64,95,107-113 |

## Text and scope

* No numerical slips found. At results/t338_339.md:3, “bottom 50%”
  names a cutoff. The actual low share is 1008/2020 because ties are
  excluded.
* findings.csv:361 goes beyond the measurement when it rules out later
  additions. A later addition that fits available space could leave the
  same width. This test addresses excess glyph count only.
* The hypothesis at tasks.csv:340 mentions T252 fused words. Its rule
  and results/t338_339.md:19–26 cover three marks, as acknowledged at
  findings.csv:362. No conclusion about fused words follows.

## Reproduction

Input `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` has SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
Run from the worktree root with `PY` pointing to a 3.10 interpreter.
Use the standard library and one process at niceness 10. All three
verification runs exited 0 and all mutations exited 1. Two serial
reruns reproduced all ten generated CSVs byte for byte. The source
audit in unstated.csv is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1414_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1414/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1414_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1414_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1414_checks.py "$data" "$out"
    diff -r results/t1414/blind "$out/blind"
    for file in checks cutoffs lines pools stages summary tokens
    do
        cmp "results/t1414/$file.csv" "$out/$file.csv"
    done
done
```
