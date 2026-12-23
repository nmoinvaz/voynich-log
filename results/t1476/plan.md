# T1476 plan: recount of T419a (issue #1079)

Written before any count.

## Read before the blind pass

results/t419a/t419a.md, T419's row in tasks.csv, F457 in findings.csv, the issue. The report does not
state the decision rule fully, so the module docstring of scripts/t419a_rare_glyphs.py was also read
(docstring only, no code).

## Parse

1. ZL = dl/ivtff/ZL3b-n.txt, IT = dl/ivtff/IT2a-n.txt. Skip comment lines. Page headers give $L (A/B).
2. Paragraph text = loci whose type starts with P. `<%>` marks a paragraph's first line.
3. `<->` and `<~>` break words; other `<...>` removed. `[a:b]` reads a. Braces and apostrophes are
   removed and their letters kept. `.` and `,` both break words. Lowercase.
4. A word with any character outside a-z (`?`, `@nnn;`) is dropped.
5. Units: ch, sh, cth, ckh, cph, cfh, else single letters.
6. Rare glyphs: g x b j u z v c h (c and h as lone units). Common units: the others with >= 200 tokens.

## Counts

- Attested: word count >= 2 in the same transcription's paragraph text, counted on the text as
  written (planting does not change the counts).
- S*(c): share of the glyph's tokens whose word, with that one position set to c, is attested; S* is
  the maximum over common units, ties to the more frequent unit. D: the same with the position
  deleted. Any: share with at least one attested substitute.
- Controls, 200 draws per cell at the glyph's n, sampling without replacement:
  - slip: unit uniform from the common units, n of its tokens relabeled to a new sign; named = share
    of draws with S* partner equal to that unit; S* mean and 5th percentile.
  - mark: n word tokens, new sign inserted at a uniform position; D mean and 5th percentile.
  - letter: unit uniform from the common units, n of its tokens; S* over partners other than itself,
    and D; means and 95th percentiles.
- Percentiles: sorted[10] (5th) and sorted[190] (95th) of 200.
- Pass per cell: named >= .80 and slip S* 5th > letter S* 95th, and mark D 5th > letter D 95th.
- Glyph call (n >= 10): slip if S* >= slip 5th and > letter 95th; else extra mark if D >= mark 5th and
  > letter D 95th; else own sign if S* and D <= their letter 95th; else between.
- Alignment: same locus id in both files with equal word count; same word index. The other word
  matches as prefix + middle + suffix around the glyph: middle = glyph is "same", another single unit
  is a swap, empty is "(none)", anything else is "other".
- Placement: share of the glyph's tokens word-first, word-last, in a line-first word, in a line-last
  word, in a paragraph's first line. Baselines: all unit tokens for word-first/last, all words for
  the line and paragraph columns.
- RNG: random.Random seeded from a fixed string per transcription and glyph. No set iteration.

## Tolerances

- Exact values (token counts, S*, D, Any, partner, partner counts, alignment and placement shares,
  word lists): match to the last printed digit.
- Named share p over N=200 draws: |diff| <= 4*sqrt(SE_t^2 + SE_o^2) + 0.005, SE = sqrt(p(1-p)/200),
  SE_t = own SE * sqrt(200/target draws). If either p is 0 or 1, both SE use
  pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2).
- Draw means: SE = sd/sqrt(200) from own draws, SE_t the same scaled by draw count; same formula.
- Draw percentiles: SE = bootstrap sd of the percentile over 2000 resamples of own draws (fixed
  seed); same formula.
- Target draws are taken as 200 until its code is read; then the count it ran is used.
- A gate decided by one draw is judged by the tolerance of the value behind it, not as exact.

## Deciding rows and rule

Deciding: the 10 control cells (glyph and n, named, the eight mean and percentile values, pass), the
control outcome, the verdict control-failed, and F457's three control figures (56-60%, 57-71%, all
10 cells fail). Exploratory, checked but not deciding: the Voynich table, its readings, the under-10
table, the alignment and placement table and the prose counts on g, b, x, lone c and h.

supported: every deciding value matches and the control outcomes and calls follow. refuted: one fails
under the judged reading, with a concrete case. undecided: a check cannot run.

Steps left open by the sources are settled by the reviewed code after the blind push, listed in
unstated.csv, and judged under its convention. If logged values need a different loader, both are
reported.
