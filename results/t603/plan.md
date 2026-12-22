# T603 plan: on the open sheet he reuses the spelling he last used for each letter

Issue #219. Written and committed before any T603 text was made or scored.

## Hypothesis (the scribe's process)

T535's cipher scribe has one bifolio open, the tables and cards on the desk and the Latin exemplar beside him. For
the next piece of one or two letters he looks back over the sheet, finds how he last wrote that letter there, and often
writes it the same way again instead of going to the chart or drawing a card. Each sheet then settles on its own
spellings, its partner leaves share words, and no run of cipher words is copied.

## Can the evidence go both ways?

Yes. Reuse may make partner leaves alike while word-pair MI and near-repeats hold, or it may leave the sheet's words
too mixed to move the excess (a pair needs both halves to match), or thin the spellings and move MI and near-repeats.

## What "the spelling last used" means, fixed

- **Letter and role:** a role is whole word (a single letter), first half or second half of a pair. The memory holds
  one spelling for each (role, letter): the table spelling he last chose for it on the open sheet.
- **Table spelling, not the pen's ending:** T535's change of the last glyph (m .25) is made afresh each time, like the
  running together of words. What he remembers is the spelling of the letter before that change. This differs from
  T577, which copied the written word.
- **Written words only:** a spelling is remembered once it is on the page. A choice redrawn at a line start is not.

## How it overrides the chart and card, fixed

- At each unit, if anything is remembered for its letter or letters, one draw with chance c from its own generator
  `reuse {seed}`.
- **Single letter:** the remembered whole-word spelling is written.
- **Pair, both halves remembered:** the two remembered halves are written. The chart, cards and card habit are not
  consulted.
- **Pair, one half remembered:** the word is chosen the usual way and the remembered half takes the place of its half.
- **Unambiguity:** a pair built from remembered halves must pass the test the scribe already applies (not a
  single-letter code, no other pair of codes spelling it). If it fails, the usual choice stands.
- **Line start:** where T535 redraws a word because it moved to a new line, a reused spelling is kept as it is.
- **Usual choice:** unchanged (chart q, cards, card habit h .4 over five words).

## Sheet memory, fixed

Cleared when the next page belongs to another sheet. Kept across the pages of one sheet (either leaf, any side, any
foldout). A sheet lies within one quire, so its tables do not change under it.

## Fixed design

- T577's scribe without copying (c 0 there): word-bounded pieces, sheet-by-sheet writing in a shuffled stack within
  each quire, tables revised per quire (r .05), s 2, strict edge-keeping revisions, h .4, f .08, m .25, q .70 (B) and
  .50 (A). T577's code is imported and not edited.
- Latin Bible, `vx.bible`, the first 60,000 words (Genesis on), first 56,000 letters.
- Grid c in {.25, .5, .75, 1}.

## Cell rule, fixed

Fit on B, seeds 1010-1012. Eligible: reader at least 99% on all three. Chosen: lowest median T448 misses; tie by
lowest total misses over the three seeds; tie by smallest c. No other value of c is added.

## Seeds, fixed

Fit 1010-1012 (B only). Verdict 1013-1017, A and B. All four c are run on the verdict seeds, so the refutation clause
and the per-c report use the same seeds. Only the chosen c is scored against the favored clause. c 0 on the verdict
seeds is run as a descriptive baseline and takes no part in the decision.

## Measures

Partner excess and nesting slope (T554's `sheet_stats`), share of units reused (all letters from the sheet, or one of
two), the 12 T448 traits with per-seed miss lists, word-pair MI, near-repeat excess, `gates.py` edge excess,
singletons and h2, word types per 10k, the same word twice in a row (T549), reader accuracy.

## Controls, run first

1. c 0 reproduces T577's word-bounded no-copy baseline (`results/t577/base/` at b24c332, seeds 870-874, A and B),
   lines and layout, byte for byte.
2. T554's partner-excess code on the Voynich gives -12.12.
3. Reader at least 99% on every text of the chosen c, checked after writing and before scoring the verdict texts.

A failure of 1 or 2: control-failed, nothing is run. Under 99% on a verdict text: control-failed, the verdict texts are
not scored. Another arm under 99% is flagged and not counted as evidence.

## Decision rule (issue #219)

- **Favored** if at the chosen c: partner excess (A plus B, one book per seed) is inside -16.59 to -7.72 on at least 3
  of the 5 verdict seeds; and, in both A and B, the median near-repeat excess is within 25% of the Voynich's and the
  word-pair MI trait is in band (not a T448 miss) on at least 3 of 5 seeds.
- **Refuted** if at every c the median partner excess of the five verdict seeds is no lower than T577's c 1.0 median,
  -5.12 (that is, -5.12 or closer to zero or positive).
- **Undecided** otherwise.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed for the chosen c.
Anything chosen after seeing results is labeled exploratory.
