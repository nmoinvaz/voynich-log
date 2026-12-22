# T494 plan: how much mis-splitting the table-cycle test tolerates

Written before any scoring. Script: `scripts/t494_split_tolerance.py`. Depends on T472 (F560, control-failed).

## Question

T472's cycle test (z_G) finds every planted cycle with true units (24 of 24 cells) and none with T423's blind units.
How many true units may the segmenter get wrong before the guard stops finding a planted cycle? And how many does the
mdl segmenter (`H.segment`, T423) get wrong on Naibbe, and does it disagree with itself on Timm's text? This task
measures only that. It fits no key, runs no solver, and does not run the cycle test on the Voynich.

## Process under test (a scribe's physical process)

As in T472: the scribe keeps n tables of half-word spellings and takes the next table for each unit he writes, going
back to table 0 at each line, paragraph or page. Here we then let a reader (the blind segmenter) cut the written words
into units wrongly, and ask when the position-mod-n pattern becomes unreadable.

## Imported unchanged from T472

`generate` (the plant, rotated tables, strips of 138 spellings, layouts A and B poured with a Naibbe window), `slots`,
`evaluate` (role-restricted shuffle inside each paragraph, 200 shuffles), `guard` (D(n), neighbors n-3..n+3), z_G, z_L,
ZBAR = 4. Planted n in 2, 3, 6, 13; restart level line, paragraph, page; layouts A, B. Cell = (n, level, layout): 24.

## Split-error injection (new)

Errors are made on the true units of a planted word, then scored with the same `slots`/`evaluate`.

- A true unit is a mis-split ("unrecovered") if it is not among the units the segmenter gives for that word at the same
  place. **k = percent of true unit tokens unrecovered**, over the whole planted text. Word-level share is reported too.
- Errors are made per word type, as the segmenter makes them (it gives every token of a type the same split). Types are
  taken in a seeded random order and added while the unit count stays at or under k% of all units; the draw stops at
  95% of k or less when no type fits. The realized k is recorded.
- Three kinds:
  - **count**: the number of units changes. A whole word W of at least 2 glyphs is cut into P+S at a random glyph
    boundary (1 unit lost), or a P+S word is merged into W (2 units lost). Every later position in the line, paragraph
    or page shifts by one.
  - **shift**: the count is kept. A P+S word of at least 3 glyphs gets its cut moved to another random glyph
    boundary (2 units lost). No position moves; unit identities change.
  - **mix**: share m of the unrecovered units come from count errors, the rest from shift errors. m is the share
    measured for the mdl segmenter on original Naibbe, per layout (part B below), so mix runs after part B.
- k grid: 0, 2, 5, 10, 20 (k = 0 shared by all kinds).

## Draws and seeds (fixed now)

- 20 draws per (kind, k, cell). Draw r = 0..19.
- Planted text of draw r: the T472 generator seeded `Random("472-plant-{n}-{level}-{layout}-{r}")`. Draws 0..7 are
  exactly T472's replicates; 8..19 are new.
- Error draw: `Random("494-err-{kind}-{k}-{n}-{level}-{layout}-{r}")`.
- Shuffle draw (same for every kind and k, so k is a paired comparison): `Random("494-shuf-{n}-{level}-{layout}-{r}")`.
- 200 shuffles per evaluation, as in T472's control.
- Segmenter seeds, part B: see below.

## Detection call (fixed now)

A draw is **detected** when z_G (role-restricted null) at the planted n and at the planted restart level is above 4.
Same call as T472's control. z_L is stored and reported, not used for the tolerance.

## Controls, run first, output kept even if failed

1. k = 0 with T472's exact path (its seeds, its shuffle stream, replicates 0..7, true units): must return 24 of 24
   cells detected, and z values identical to the oracle arm of `results/t472/control.jsonl`. If not, report the
   failure and stop; no tolerance is reported.
2. k = 0 on the new draw seeds (20 draws per cell): at least 18 of 20 in every cell, else stop.

If a control fails: control-failed, no tolerance, no estimate used.

## Tolerance rule

For each kind and restart level: a k **passes** when every cell of that level (4 n x 2 layouts) detects in at least
18 of 20 draws (90%). The tolerance k* is the largest grid k below the first failing k (0 if k = 2 fails). The true
crossing lies between k* and the next grid value. The pooled detection rate over the level's cells (160 draws) is
reported per k, with the linear crossing of 90% as a secondary (exploratory interpolation). The weakest n sets k*;
per-n rates are reported.

## Part B: how many units the mdl segmenter gets wrong

Same unit definition as k. Per word token: correct; split (true W cut into P+S: 1 unit lost); merge (true P+S joined:
2 lost); shift (same count, other cut: 2 lost). Reported as unit error %, count-error share m, shift share, and the
word-level share.

1. **Naibbe, T423's own run**: first 23,000 Naibbe words, pages of 250, `H.segment(..., "mdl", Random("423-mdl-{s}"))`,
   seeds s = 0..9 (0..2 are T423's). True units from T420 `parse`.
2. **Naibbe in layouts A and B**: the original Naibbe window poured as T472's `generate(kind="naibbe")`, replicates 0..11,
   blind seed `472c-naibbe-0-line-{layout}-{rep}` (T472's). This is the pipeline's error for the T472 cycle test; m used by
   the mix arm comes from here (mean over the 12 replicates, per layout).
3. **Planted texts**: the blind error on T472's re-spelled planted texts (replicates 0..7, seed `472c-plant-{n}-{level}-
   {layout}-{rep}`), by n. Context only: T472's blind arm saw these errors. Used for the consistency check below.
4. **Timm**: no true units, so only disagreement between segmenter seeds. Timm's first 10,832 words, pages of 250 (T423
   layout N), seeds `Random("494-timm-{s}")`, s = 0..9, all 45 pairs. It is **not an error rate**.
   Disagreement d is, over all tokens, half the units in either split that the other lacks, as a share of the mean
   unit count. The symmetric error of a split against a truth, e_sym, is the same quantity with the truth as the other
   side (it equals the unit error for shift errors and is the mean of the split and merge losses for count errors).
   Unit sets differ by a metric, so d(i,j) <= e_sym(i) + e_sym(j): for any truth, one of two seeds has e_sym at least
   d/2. So d/2 is a floor for the error, not an estimate of it. Token-level disagreement (share of word tokens split
   differently) is reported beside it, with the count and shift parts.
5. Calibration on Naibbe: the same seed disagreement d on Naibbe against the known error, to see how d/2 relates to
   the true error.
6. Exploratory (not in the rule): seed disagreement on the Voynich layouts A and B, same seeds as Timm. No cycle test is run.

## Decision rule

Per restart level, in A and in B:

- Naibbe error e = mean unit error of the mdl segmenter on original Naibbe in that layout (B.2).
- Timm floor f = mean pairwise disagreement d / 2 (B.4), compared with k* as an e_sym; the ratio e_sym / e on Naibbe (B.2)
  is reported so the reader can convert.
- **Rerun of T472 on the Voynich is allowed** only if e <= k*(mix) and f <= k*(mix) at that level, in both layouts.
- **Not allowed** if either exceeds k*(mix). Between k*(mix) and the next grid value, counts as not allowed
  (conservative); such a case is reported as undecided.
- Count and shift tolerances are reported separately next to the error of each kind.
- Even when allowed, the Voynich's own error is unknown, since it has no truth. "Allowed" means only that the proxies
  are under the tolerance.

## What would favor or refute

- Favors a rerun: tolerance for the mix is at or above the Naibbe error and the Timm floor, with k = 0 detection intact.
- Refutes: the tolerance is below the smallest proxy error, so blind units cannot serve this test at this error.
- The evidence can give both: the positive control (k = 0) shows the test has power; k > 0 shows where it ends.
- Limits: the planted cycle is T472's (n <= 13, rotated 138-spelling strips); the tolerance is for that plant. Type-level
  random errors may be milder than the segmenter's real, systematic ones; the comparison of predicted and observed
  T472 blind detection (B.3) checks this, and is exploratory.

## Exploratory (labeled as such when reported)

Finer k than the grid, token-level independent errors, other cuts than uniform, interpolated crossings, the
consistency check against T472's blind detection, Voynich seed disagreement.
