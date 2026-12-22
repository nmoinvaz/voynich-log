# T589 plan: he copies the sheet's cipher word, but his pen slips now and then

Issue #205. Written and committed before any T589 text was made or scored.

## Hypothesis (the scribe's process)

T577's scribe has one bifolio open and the tables on the desk. When a Latin word comes round again he copies the cipher
he already wrote on the sheet. Copying from the page, he now and then writes for one letter the form another column of
his tables gives for that same letter. The partner leaves still share their forms, fewer runs are copied exactly, and
the reader, who only undoes the cipher, is unaffected.

## Can the evidence go both ways?

Yes. Slips may restore near-repeats and lower word-pair MI while the partner excess holds, or they may wear the sheet's
forms apart so fast that the excess falls back toward no copying, or be too small to move any of the three.

## What "the same table" means here

A single column of the chart (alpha, beta1, ...) holds exactly one spelling for a letter in a given position, so a slip
kept inside one column could never change anything. "Table" is read as **the table set on the desk**: the six columns
of the current quire's tables. A slip takes the spelling another column of that set gives for the same letter in the
same position (single letter, first of a pair, second of a pair). This is chosen before any run.

## Slip rule, fixed

- **What can slip:** only a copied cipher word (the spelling of one piece of one or two letters, before any running
  together). A word worked through the tables never slips.
- **Chance:** s, drawn once for each copied cipher word, from its own generator `slip {seed}`.
- **Unit:** the part that writes one letter. For a single letter it is the whole word. For a pair it is the first or the
  second half, each with chance 1/2.
- **New spelling:** another column's code for that letter in that position, drawn by card weight. It must change the
  glyphs, and a pair must stay unambiguous by the test T577's scribe already applies (not a single-letter code, no other
  pair of codes spelling it).
- **No other spelling:** if the drawn half has none, the other half is tried. If neither has one, the word is copied
  unchanged and counted as a failed slip.
- **What is remembered:** as T577, the last complete form on the open sheet. A slipped word therefore becomes the form
  he copies next.
- **All else:** as T577 c 1.0 (word-bounded pieces, sheet-by-sheet shuffled stack, r .05, s 2, strict edge-keeping
  revisions, h .4, f .08, m .25, q .70 B and .50 A). T577's code is imported and not edited: the slip is applied where
  its queue hands the scribe the next copied word.

## Addition: a copied word with a changed final glyph

Added after the first run stopped at its first slip, before any slipped text was written or anything scored. T577's
scribe changes the final glyph of some words (m .25), so a copied word need not be a table spelling as it stands. Its
columns are those of the code that differs from it only in the last glyph. If the slipped part holds the final glyph (a
single letter, or the second of a pair), the new code is written as the table has it. If the first of a pair slips, the
changed final glyph is kept when the reader can still undo it, else the table's own glyph is written. "Reads as its
letter" means the reader on the desk, which undoes the changed glyph, offers that letter for the word.

## Cell rule, fixed

s in {.1, .25, .5}. Fit on B, seeds 940-942. Eligible: reader at least 99% on all three. Chosen: lowest median T448
misses; tie by lowest total misses over the three seeds; tie by smallest s. No other value of s is added.

## Seeds, fixed

Fit 940-942 (B only). Verdict 943-947, A and B. All three s are run on the verdict seeds, so the refutation clause and
the per-s report use the same seeds. Only the chosen s is scored against the favored clause.

## Controls, run first

1. s 0 reproduces `results/t577/B_seed870` (lines and layout) byte for byte.
2. T554's partner-excess code on the Voynich gives -12.12.
3. Reader at least 99% on every text of the chosen s, checked after writing and before scoring. Also, every slipped
   spelling is looked up in the reader's own tables and must read as its letter.

A failure of 1 or 2: control-failed, nothing is run. Under 99% or a slip read wrong on a verdict text: control-failed,
the verdict texts are not scored. Another arm under 99% is flagged and not counted as evidence.

## Decision rule (issue #205)

- **Favored** if at the chosen s: partner excess (A plus B, one book per seed) is inside -16.59 to -7.72 on at least 3
  of the 5 verdict seeds; and, in both A and B, the median near-repeat excess is within 25% of the Voynich's and the
  word-pair MI trait is in band (not a T448 miss) on at least 3 of 5 seeds.
- **Refuted** if at every s the median partner excess of the five verdict seeds is no lower than -5.12 (T577 c 1.0),
  that is, -5.12 or closer to zero or positive.
- **Undecided** otherwise.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed for the chosen s.
Anything chosen after seeing results is labeled exploratory.
