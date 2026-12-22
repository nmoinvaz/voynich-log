# T541 plan: the scribe runs words together only where the join makes a well-formed word

Issue #157. Written and committed before any T541 text was generated or scored.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, six tables and a deck of cards on the desk, as in T535. When the chance of
running on comes up, he has written one word and has the next spelling in mind. He writes it onto the last word only
if the two together still look like a word of the script: the joined form is slot-regular under T463's classifier
(`t463_slots.classify_word` gives R on `eva_to_slot` of the joined glyphs; unreadable counts as irregular).
Otherwise he lifts the pen and writes it as its own word.

## The fusion rule, exactly

- At each place where T535 draws its fusion chance (a word already on the line, chance f), the scribe spells the next
  unit as usual and tests the join.
- Regular join: the two are written as one word, as in T535.
- Irregular join: the spelling is written apart, by the ordinary path (width check included). If the line already has
  its word count, the unit is not used up: it opens the next line and is spelled again there.
- Chance not drawn: the pair is written apart, whether or not it could have been joined. A pair is never sought out.
- The test is on the whole joined word, so a chain of joins must stay regular at every step.
- Line width keeps T535's factor 1/(1-f), although the realized join rate is lower than f.
- The reader is T504's, unchanged, with the same prior f for a join.

The share of pairs eligible is counted over the places where the chance came up (a random sample of adjacent pairs).

## What is already known, and can the evidence go both ways?

Split share can land on either side of the bars, since f raises it by an unknown amount.

The favored outcome is close to unreachable by construction, and this is stated before running. T529 (F608) found
that the Voynich's irregular one-off words split into two common words as often as its regular ones do (44.6% and
40.9% in B). So the Voynich has many irregular splits; its split words do not all stay regular. A rule that only ever
makes regular joins adds splits to the regular class alone. The f 0 ratio is already .32-.81 (T529 control 5), and
regular-only joins should push it lower, away from the required 0.8-1.3. The run still measures split share,
singletons and type count, which are not settled in advance.

This is not a blind design. Every part of the scribe was chosen after its own runs were seen, on the same plaintext
and target. Only the join test and the seeds 640-644 are new.

## Settings

T535's: r2, m .25, fixed card order, s 2, edge-keeping strict quire revisions r .05, card habit h .4, q .70 (B) and
.50 (A). Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
`PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls, run first

1. With the join test off, f .08, the script reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
2. T518's three controls of the slot-regular classifier pass.
3. T529's irregular/regular ratio on the Voynich reproduces .95 (A) and 1.09 (B).
4. On every text no spelling is shared between letters on any table and no entry has a changed edge.
5. The reader recovers at least 99% of the plaintext letters on every verdict text. On the grid, an f with any fit
   seed under 99% cannot be chosen.

A failure of 1-4, or of 5 on a verdict text, or no grid f passing the reader: control-failed, verdict texts not
scored against the Voynich.

## Fit and verdict (issue #157)

Grid f in {.08, .15, .25}, B, seeds 480-482. Chosen: median split share closest to Voynich B (41.2%), among f whose
three readings are all at 99% or more; tie to the smaller f. A is not used in the choice.

Verdict seeds 640-644, A and B, at the chosen f. All figures are medians of five seeds.

- **favored**: in both sections split share within 25% of the Voynich (relative), singletons within 10% (relative),
  T529 ratio in 0.8-1.3; and median T448 misses B at most 1, A at most 2.
- **refuted**: no grid f gives median B split share within 50% of the Voynich (relative) with the reader at 99% or more.
- **undecided** otherwise.

## Also reported, deciding nothing

The 12 traits per seed, `gates.py` singletons, h2 and edge, split share, T529 ratio, types per 10k, reader accuracy,
share of pairs eligible and joins made. For the graph, unrestricted joins at the same f and fit seeds (B), and T539's
f 0 texts. Every scored text is saved.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. T529's ratio
abstains where a class has under 30 one-off words. Anything chosen after seeing results is labeled exploratory.
