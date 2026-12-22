# T556: paragraph-start sign changes, registered at a size both layouts can see

## Hypothesis
A 15th-century scribe works with a sign table on the desk. At each new paragraph he exchanges a few
of its values, then writes on. The glyph mix then shifts across a paragraph start more than it does
over the same distance inside a paragraph. T492 (F619) saw this reliably in A's layout only at 4 or
more changed signs, so the registered control size is 4 (two exchanged pairs).

## Strongest alternative
A register. Paragraph-final lines and second lines are written differently (final lines are short and
carry paragraph-end forms; second lines follow the display first line). The across pair of T492 has
the previous paragraph's final line in its left window and the current second line in its right
window, so such a register alone could raise the across change. A swap changes the mix at the
paragraph start only. A register shows up between a paragraph's own lines as well.

## Across measure (T492, imported, not edited)
`t492_swaps.pairs` / `score`: two 30-glyph windows one line apart, across a paragraph start
(previous paragraph body against this paragraph's line 2) against pairs inside one paragraph of 3 or
more lines on the same page. Jensen-Shannon divergence. Null and p from `t453_disk.test` (labels
shuffled within a page, 10,000 draws, seed 453, one-sided). Effect = across minus within.

## Register control (new; fixed here, before any Voynich run)
Windows are 15 glyphs, not 30. Final lines are short (A: only 37 of 232 paragraphs end on a line of
30 or more glyphs, 107 on 20 or more, 157 on 15 or more; B: 195, 338, 391). Both windows lie inside
one line each and the two lines are adjacent, nothing skipped:
- left = the last 15 glyphs of line i; right = the first 15 glyphs of line i+1. Both lines need 15 or
  more glyphs. Line 0 is the display line and is never used.
- Final pair ("last vs the line before"): i = n-2, i+1 = n-1, in paragraphs of 3 or more lines.
- Second pair ("second vs third"): i = 1, i+1 = 2, in paragraphs of 4 or more lines, so the third line
  is not the final line.
- Reference pairs: i >= 2 and i+1 <= n-2, in the same pages (neither the second line nor the final
  line is involved), paragraphs of 5 or more lines.
- Change = same JSD. Each register pair is tested against the reference pairs with
  `t453_disk.test` (same null, same draws, same seed 453). p is one-sided: more change than the
  reference.
- Effect read: if the final or second pair changes more than plain adjacent body pairs, that line is
  a register.

## Controls (run first, outputs kept even if failed)
Latin Bible, the first 60,000 words (`vx.bible("Latin")[:60000]`; A takes the words from 0, B from
30,000), laid into each layout by `t453_disk.latin_layout`, 20 signs as in T492.
1. Across measure, seed 556: no swap p > .05, and 4 changed signs (2 exchanges per paragraph start,
   accumulating) p < .01, in both layouts. Power over 20 seeds (556 to 575): share with p < .01 at
   least 90% in both layouts. Fail any of these: control-failed, Voynich not scored.
2. Register tests on the same Latin texts: no swap (seed 556) and 4-sign swap. Both register tests
   should give p > .05. Descriptive for the swap texts (a swap should not look like a register).
3. Planted register (new, to see whether the register comparisons can detect one): no swap at
   paragraph starts, but on every paragraph-final line (or every second line) 4 signs (2 exchanges,
   fresh random pick per paragraph, not accumulating) take other values for that line only. Reports
   the register tests and the across measure on these texts, power over 20 seeds. The register
   comparisons count as able to detect a register if the matching test reaches p < .01 in at least
   80% of seeds in that layout.

## Decision rule (Voynich ZL, A and B apart)
- Favored: across p < .01 in both layouts and all four register comparisons (final, second; A, B)
  p > .05.
- Refuted: across p > .2 in both layouts.
- Otherwise undecided. In particular, across p < .01 with any register comparison p <= .05 is
  undecided: a register cannot be told from a swap.
- Abstain: if control 1 fails, control-failed. If a layout's register comparison cannot detect the
  planted register (under 80%), its p > .05 is not read as absence and a favored result becomes
  undecided. The planted-register abstention rule (item 3) and the register no-swap check (item 2
  p > .05 in both) are my additions to the coordinator's rule; they can only turn favored into
  undecided.

## Notes
- Not tested here: topic breaks at paragraph starts beyond the Latin no-swap control, which keeps
  the layout but has no topic structure beyond the Bible's own.
- Anything done after the Voynich scores is exploratory and labeled so.
