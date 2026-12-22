# T580 plan: he lifts after one pair as a rule, but now and then runs on to a third unit

Issue #196. Written and committed before any T580 text was generated or scored.

This is not a blind design. T579 (F649) showed the hard cap at 2 and at 3, and T561 (F626) a soft cap, before this plan.

## Hypothesis (the scribe's process)

The cipher scribe is T579's: the Latin Bible, his card deck and four of his six tables (chart r2) on the desk. He lifts his
pen by the glyph he just wrote (p_f .85 after a word-final glyph, p_o .3 otherwise, p_h between the two halves of an
entry). He does not run words together. His habit is to stop a written word at one prefix-suffix pair (two half-units).
Now and then, when he would have to stop and his hand has not lifted, he carries on, and then stops at three at the
latest.

## The rule, exactly (fixed here)

- Half-units are T547's: a prefix or suffix counts 1, a whole-word spelling (or a pair that cannot be split) counts 2.
- Every written word opens with a limit of 2.
- The limit **bites** when it would force a space that the glyph habit did not give: (a) a part has brought the word to 2
  and the pen draw said "no space", or (b) the word holds 1, the pen is down and the next spelling counts 2.
- When it bites and the word would reach no more than 3, one draw is made from its own stream (`run on <seed>`). With
  chance x the limit of this word becomes 3; otherwise he lifts.
- So there is at most one draw per written word, and only for words that reach the limit with the pen still down. A word
  that the glyph habit ends at 2 draws nothing.
- At limit 3, T579's cap 3 rules apply: after a part that brings the word to 3 or more he lifts, and he lifts before a
  spelling that would take it past 3. Running on only raises the limit: the glyph habit still decides whether he lifts
  before the third half-unit. After case (a) the next spelling may count 2; it does not fit (2 + 2 > 3), so he lifts.
  Such a word was granted the run-on and ends at 2.
- A word never exceeds 3, and a granted run-on does not carry to the next word.
- x 0 is T579's cap 2 and x 1 is T579's cap 3.
- Line width: written words expected under the same rule, computed exactly over the first 20,000 units, as T579 does.
- Reader: T546's, unchanged and not told the cap or x.

## How this differs from T561's overrun

T561 ran a soft cap on T546's six-table scribe (p_f .95, p_o .1). At two half-units he lifted anyway with chance c when
the glyph habit would run on, **and drew the same chance again after every later part**. There was no upper limit: a
word that ran on could reach 4 or more, stopped only by c or the habit. Here there is one draw per word, it raises a
hard limit from 2 to 3 and never higher, and the scribe is T579's four-table one with T557's inner lift.

## Code

`scripts/t580_soft_cap_run_on.py` imports `t579_tables_lift_cap.py` and edits nothing. It compiles T579's own `place` and
`width` source in a copy of that module's names, replacing only the four cap lines of `place`, and the expected-words
count.

## Controls, run first

1. x 0 reproduces `results/t579/B_seed890` (lines and layout) byte for byte, with the recorded reader share.
2. x 1 reproduces T579's cap 3 grid texts `k3_h050_B_seed480` and `k3_h100_B_seed481` (branch
   `agent/t579-tables-lift-cap`, read with `git show`) byte for byte, with the recorded reader share.
3. The expected-words count at x 0 and x 1 equals T579's `words_expected` at cap 2 and cap 3.
4. The reader recovers at least 98.5% of the letters of every control text and every later text.
5. No shared spelling between letters on any table, no changed edge, and no written word over 3 half-units (over 2 at x 0).

Any failure is control-failed: it is reported and nothing more is scored.

## Grid and choice (B, fit seeds 480-482)

x in {.1, .25, .5}, p_h in {.05, .1}. Per cell, medians over the three seeds; the reader is the lowest.

- **Eligible**: gates edge excess within 20% of Voynich B and split share within 15%.
- **Pick**: among eligible cells, fewest of the 12 T448 traits missed. Ties go to the smaller sum of the relative errors
  of edge excess and split share, then the smaller p_h, then the smaller x.
- **Fallback** (as T579): if none is eligible, pick by the same order among cells with types per 10k, edge excess and
  split share all within 25%. Failing that, the cell with the smallest of the largest of those three errors.
- **Refuted** if no cell brings B types, singletons (`gates.py`), edge excess and split share within 25% together.
  Verdict texts are still written at the picked cell; they are then exploratory and decide nothing.

A is held out: it takes no part in the choice.

## Verdict (fresh seeds 900-904 at the picked cell, B and A)

- **control-failed**: any text under 98.5% recovery, a shared spelling, a changed edge or a word over the limit.
- **refuted**: as above, on the B fit seeds.
- **favored**: in both sections the T448 edge trait and the R trait are each in band on at least 4 of 5 seeds, median
  types and median singletons within 10%, median split share within 25%, median misses B at most 1 and A at most 2.
- **undecided** otherwise.

Also reported, deciding nothing: edge MI, word-length CV and mean, share of written words with 1, 2 and 3 half-units, h2
(characters and glyphs), near-repeat excess, all 12 traits and per-seed misses.

## Can the evidence go both ways?

Yes. Types at x .1 to .5 lie somewhere between cap 2 (2,113) and cap 3 (about 2,750), but singletons, coupling and split
share need not move together: coupling at cap 3 already overshoots, and singletons may only recover near cap 3.

## Abstaining

Seeds are not replaced or added. A text with no unambiguous spelling is recorded as undecodable and its cell cannot be
picked. Anything chosen after seeing results is labeled exploratory.

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes.
