# T725 · Which closing units rise on line-opening words?

Plan for [#328](https://github.com/nmoinvaz/voynich-log/issues/328). Fixed before the gate and before any observed share.

## Samples

T715's First sample (T704 variant i: continuing lines, paragraph-first lines included, at least 4 readable words).
ZL3b-n primary, IT2a-n and GC2a beside, sections A and B apart. B decides. T715's `baseline` must reproduce the
T667 and T704 comparisons.

## Unit

T715's `parts`: set the first glyph aside, take the longest ending `[ao]?i*[nrlmsg]` or `y`. A word with no ending
has no unit. It stays among the words of its line and is not tested.

Units by length in glyphs:

| Class | Lead-in before the final glyph | Examples |
|---|---|---|
| short | none | r, l, y, n |
| middle | one glyph | ar, or, al, ol, in |
| long | two or more | ain, aiin, air |

The issue defines long as "two or more glyphs before the final" and short as "the final glyph alone". Middle units
are neither. They are tested and listed, and they do not enter the verdict.

## Test

T632's within-line null: a line with k of its n readable words carrying the unit gives its opener that unit with
probability k/n. The count over lines is Poisson-binomial, computed exactly in integers by T685's `distribution`,
which checks its moments against T632's. Two-sided p is twice the smaller inclusive tail, at most 1.

A unit is tested when at least 30 opening words carry it. Benjamini-Hochberg at q .05 over the tested units, per
reading, section and sample. A riser passes with more openers than expected, a faller with fewer.

## Power gate

Per reading and section. The planted unit is the long unit carried by the most words of any position on the sample's
lines. Each of 20 trials (Random(725), restarted per cell):

1. Sort each line's words, then exchange the opener with a uniformly chosen position. The observed opener is not used.
2. Add round(0.5 × expected count) openers carrying the unit, by exchanging the opener with such a word on lines
   chosen without replacement among those whose opener lacks it (T685's `plant`). This raises the expected opener
   count 1.5 times.
3. Run the whole test on the trial, with the 30-opener floor and BH applied to the trial's own counts.

Found means the planted unit is a riser. A cell is testable when it is found in at least 16 of 20. Trials with no
plant are reported too. T632 planted no rise, so this is T685's swap plant.

## Verdict

In this order:

1. Untestable, no verdict, if any of the three B readings fails the gate.
2. No habit if no unit passes BH in ZL3b B, rising or falling.
3. Long-unit habit if at least one long unit rises in all three B readings and no short unit rises in all three.
4. Else mixed.

A and its gate are reported and do not enter the verdict.

## Beside

- The same test and gate on T715's Final sample (paragraph-final last words).
- The five commonest whole opening words carrying each riser, with the count expected from their lines.
- Each unit's share of the closing-unit length excess. Summed over units as
  length × (opens − k/n) × n/(n−1) and averaged over lines, it must reproduce T715's Closer figure for every First
  cell.
- The ZL3b and other First cells without paragraph-first lines, descriptive.
- The verdict recomputed with middle units counted as long, descriptive.

## Controls

- `distribution` against every combination of a toy set of lines.
- BH on a toy vector with a known answer.
- Unit fixtures for the three classes.
- Each plant keeps every line's words.
- The T715 length reconstruction above.
