# T492: a few sign values swapped at each paragraph start

## Hypothesis
The scribe has a sign table on the desk. At each new paragraph he exchanges a few of its values,
then writes on. The glyph mix then shifts across a paragraph start more than it does over the same
distance inside a paragraph. T453 (F556) did not test this: it left out paragraph-first lines.

## Measure (fixed)
- Paragraphs as `scorecard.structure` gives them (ZL, Currier A and B apart). Paragraph-first lines
  (display register) are never inside a window.
- Window: 30 glyphs (T453's N), so both sides of every pair have the same size. Paragraph last lines
  are short, so a whole-line comparison would raise the change by sample size alone.
- Across pair: the last 30 glyphs of the previous paragraph's body against the first 30 glyphs from
  the current paragraph's second line. The one line skipped is the current first line. Both
  paragraphs are on the same page and have 3 or more lines.
- Within pair: inside one paragraph of 3 or more lines, the last 30 body glyphs ending at line a
  against the first 30 glyphs from line a+2. One line is skipped here too. The first line is never used.
- Change = Jensen-Shannon divergence of the two glyph counts (bits), from `t459_hands.jsd`.
- Effect = mean across change minus mean within change.
- Null and p: `t453_disk.test`. It shuffles the across/within labels among the pairs of one page
  (10,000 draws, one-sided, seed 453).

## Controls (run first)
- Text: Latin Bible, first 60,000 words (A uses the words from 0, B from 30,000), laid into each
  language's page, paragraph and line layout by `t453_disk.latin_layout`.
- 20 signs: the 23 Latin letters left after j->i and v->u, with k->c, y->i, z->s.
- Swap: at every paragraph start, 3 of the 20 letters are picked at random and their signs rotate
  among them. Changes accumulate.
- No swap: the same text, fixed table.
- Passes if, in both layouts, the 3-sign swap at seed 492 gives p < .01 and the no-swap text gives p > .05.
  If it fails, the Voynich is not scored.
- Descriptive: power over 20 seeds (share with p < .01) when 2 signs (one exchange), 3, 4 (two
  exchanges) or 6 (three exchanges) change per paragraph.

## Decision rule (from the issue)
Voynich ZL, A and B. Favored if p < .01 in both. Refuted if p > .2 in both. Otherwise undecided.

## Abstain
- Control fails: control-failed, no Voynich score.
- If the 3-sign power is under 80% in either layout, p > .2 is reported as undecided, not refuted.
- A favored result would not yet separate a swap from another break at paragraph boundaries (a new
  topic, or a register of paragraph-final or second lines). It would need its own follow-up.
  The Latin no-swap text covers only the topic part.
