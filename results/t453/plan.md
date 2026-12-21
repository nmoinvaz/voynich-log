# T453 plan: does the cipher disk turn at a marked letter? (fixed before scoring)

## Scribe's process
The scribe has an Alberti disk on the desk. He enciphers letter by letter. Now and then, starting a
line, he turns the inner ring and writes an index sign first so the reader can follow. The signs he
uses as index are rare as line openers. From that line on, the letter-to-glyph mapping is different,
so the glyph counts just after such a line start differ more from those just before it than at an
ordinary line start.

## Data
ZL3b paragraph lines (`t130_133.zl_lines`), glyphs as `vx.glyphs` (ch, sh, cth, ckh, cph, cfh are
one glyph each). Currier A and B separately. Hand and section from `t459_hands.page_info()`.

## Fixed design
- **Line starts:** body lines only. Paragraph-first lines (and a page's first line) are excluded as
  starts: 82-87% open with a gallows and they are a display register, which would mimic a shift.
- **Marked start:** the line's first glyph opens under 5% of body lines in that language. Gallows get
  no special treatment: each glyph is judged by its own share.
- **Windows:** the page's paragraph glyph stream. Before = the 30 glyphs before the line start.
  After = the 30 glyphs after the line's first word. The first word is skipped because it holds the
  index sign, and the rest of a Voynich word depends on its first glyph. Both windows must be full and
  inside the page.
- **Statistic:** mean Jensen-Shannon divergence (bits, unigrams) over marked starts minus the mean over
  ordinary starts.
- **Null:** 10,000 shuffles of which eligible starts are marked, within each page. One-sided
  p = (1 + null >= observed) / 10,001.

## Positive control (first)
Latin Bible (letters, j=i, v=u) poured into the Voynich A and B layouts with `scorecard.wrap_into`.
At randomly chosen body lines, as many as the Voynich has marked starts in that layout, the alphabet
is rotated by a new random offset and one of 8 index signs is prefixed to the first word. Five seeds.

A rotating cipher flattens glyph counts, so nearly every cipher letter opens under 5% of lines and the
rarity rule cannot single out the index signs. In the control, the marked starts are therefore the
lines opened by an index sign (the reader of the cipher knows them).

**Pass:** p < .01 in all 5 seeds in both layouts. Otherwise control-failed and the Voynich is not scored.

Descriptive only: the same test when only half or a quarter of the signed lines really turn the disk,
and the control under the blind 5% rule.

## Verdict rule (from the issue)
- **Favored** if p < .01 in both A and B.
- **Refuted** if p > .2 in both.
- Otherwise **undecided**.

Abstain (control-failed) if the control fails.

## Exploratory, reported apart
By hand; null shuffled within section; paragraph-first lines included as starts; marked = any gallows
opener (body lines).
