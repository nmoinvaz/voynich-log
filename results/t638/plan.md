# T638 · Do the editors' paragraph marks lean on the gallows? (#247)

Written before any split of marked starts by the line above. Known beforehand: the
overall counts (619 of 740 marked starts and 302 of 3,390 other lines open with a gallows).

## Hypothesis

The editor who added `<%>` had the page image in front of him. A short last line, a gap or a
star tells him that a paragraph ended. Where the line above runs to the margin and nothing
else shows, a tall gallows at the left edge is the cue at hand. If he used it, marked starts
under full lines open with a gallows more often than marked starts under short lines.

## Rule (from the issue)

For each adjacent line pair on a page, the upper line is short if its glyph count is under .8 of the
median over the page's lines that are not directly above a mark. D is the gallows share of
marked starts under a full line minus the share under a short line.

- Leaning: D ≥ .10 and p < .01 in ZL3b-n and in IT2a-n. One-sided p, labels permuted within the
  page, 5,000 draws, Random(638), p = (1 + hits)/5,001.
- Not leaning: the upper end of the 95% interval of D is under .10 in both. Pages resampled
  5,000 times, Random(638), percentile interval.
- Otherwise undecided.

Controls come first, on ZL's lines with 20 simulated editors each. One who marks after short
lines only must be called leaning in ≤ 1/20. One who also marks 20% of the gallows-initial
lines under full lines must be called leaning in ≥ 18/20. If either fails, the marks are not scored.

## Edge cases

| Case | Treatment |
|---|---|
| Lines | One locus of type P is one line, as the repo's loader has it. The rosettes foldout is outside the loader and stays out |
| Pages with no Currier letter | Kept. A and B are also shown apart |
| Mark | `<%>` only. An `@` locus without `<%>` is not a mark |
| Page tops | No line above, so no pair |
| New text blocks (`@`) | The line above in the file is not above on the page. No pair |
| `=` titles | Same physical line as the text before it. No pair with that text. The title is the upper line of the next pair |
| `=`, `*` after a letter in the margin column | The next line of the paragraph block. A pair |
| `+` directly after a label | Position given relative to the label. No pair |
| Glyph count | All glyphs drawn, both sides of a drawing gap. `?` and each rare sign count one. First alternative of `[a:b]`. ch, sh and the benches are one glyph |
| Gallows | First glyph of the line is k, t, p, f, ckh, cth, cph or cfh. A bench around a rare gallows (`c@132;h`) counts |
| First glyph unreadable or a rare sign | Left out of D. Its line still counts as an upper line and in the median |
| Lines cut short by a drawing | Counted as they stand, so some full lines are called short. Shown without them as a sensitivity |
| Page-last line | Not above a mark, so in the median. Shown without it as a sensitivity |
| Page with fewer than 3 median lines | Not scored. None occurs |
| No start under a full line | D undefined, called neither way |

## Simulated editors

Marks at page and block tops stay as ZL has them.

1. **By the rule.** Short means under .8 of the median over all lines of the page. He marks each line
   under a short line with probability .9. This is the issue's control and the gate. The
   first editor leaves no start under a full line, so his D is undefined and he cannot fail.
   That makes a second pair necessary.
2. **By eye.** Width is letters plus spaces, not glyphs, relative to the page median, read with a 5%
   error. He marks under the shortest lines until he has as many marks as ZL.
3. **Honest marks.** ZL's own marks with their gallows openings dealt out again among the marked starts
   of the page. Alone, and with 20% and 50% of the unmarked gallows lines under full lines
   added. Reported only. It shows whether the test can clear an editor, and how much leaning
   real marks could hide.

Editors 2 can only add caution. If the first of them is called leaning in more than 1/20, a
leaning verdict becomes undecided. If the second is called leaning in fewer than 18/20, a
not-leaning verdict becomes undecided.

Every permutation p is checked against the exact tail, the convolution of one
hypergeometric count per page.

## Reported whatever the verdict

If the gate passes, T611's and T635's paragraph splits are computed again in both readings.

- **Short-line starts only.** The first-line group, and the lower line of a pair across
  paragraphs, is a marked start under a short line. All other starts, page tops included, are left
  out. Later lines are unchanged.
- **Worst case.** Every start under a full line is an ordinary later line. Page and block tops stay
  first lines. This bounds what the editor could have added there.

T611: opening shares of its eight glyphs on first and later lines, against T632's exact
within-line expectation. T635: gallows pairs inside and across paragraphs against its
within-page expectation, where the flag travels with the lower line, plus MI and the ten
directed pairs where the inside set changes. The published numbers must return first.

Descriptive: Currier A and B, cuts .7 and .9, D from the marks in GC2a and FG2a on ZL's glyphs,
lines marked in only one of ZL and IT2a, and the share of lines marked by line above and opening.

## Limits known in advance

- D ≥ .10 would not name the editor. A scribe whose last line ran to the margin may himself have put a
  tall gallows on the next line to show the break.
- The IVTFF editor placed the marks in all these files (F520). ZL and IT2a agree on 729 marks. They are
  close to one set of judgments, and two readings are not two witnesses.
- Glyph count stands in for width. Editors saw gaps, stars and indents that no file records.
