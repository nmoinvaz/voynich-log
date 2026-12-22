# T565 plan: the scribe keeps fewer tables on his desk

Issue #181. Written and committed before any T565 text was scored.

This is not a blind design. The scribe, the plaintext and the target are T535's, and the lever was chosen after T550
showed that a heavier deck cannot shrink the stock of spellings (F634).

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, a deck of cards and only k of his six tables on the desk. The other tables are
put away with their cards. He writes, revises and runs words together as before, but from fewer spellings, so
run-together words can add one-off words without passing the Voynich's word-type count.

## Can the evidence go both ways?

Yes. Fewer tables lower the spelling stock, which lowers types, but may lower singletons and split share too, lose
traits the chart gave, or leave no unambiguous spelling for a letter pair.

## Settings

T535's (r2, m .25, fixed card order, s 2, edge-keeping strict r .05, h .4, f .08, q .70 B and .50 A), imported
unchanged. Varied: k in {6, 4, 3, 2}. `PYTHONHASHSEED=0`, `python3 -P -s -B`.

Fixed choices for k < 6:

- **Which tables.** The least carded are put away. Four tables tie at one card, so ties are broken by the deck's fixed
  order, last first. k 4 keeps alpha, beta1, beta2, beta3; k 3 keeps alpha, beta1, beta2; k 2 keeps alpha, beta1.
- **Re-deal.** The 52 cards are dealt again over the k tables by the same rule as before: base weight times rank^-2,
  rounded to 52 cards, at least one each.
- **Chart.** The chart is not rewritten. When it names a table that is not on the desk, he draws a card instead. r2
  names gamma1 after y (away at k 4 and below) and beta3 after "other" (away at k 3 and below).
- **Quire revisions** and the ambiguity check cover only the tables on the desk. The legal glyph pairs for a revision
  stay those of all six tables (the scribe's script habits).
- **The reader is told** which tables are in use: he holds only their entries, the re-dealt shares, and knows that a
  chart call for an absent table falls to a card.

## Controls, run first

1. k 6 reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
2. The reader recovers at least 99% of the letters of that text.
3. Recovery: a B text at k 3, seed 521 (not a fit seed) is the fit's target in place of the Voynich. The rule below,
   run on the fit seeds' texts, must pick k 3. The hidden text must itself be read at 99% or more.

Any failure: control-failed, and nothing is compared with the Voynich. Control 3 needs the fit texts, so they are
written and measured first; their measures do not depend on the target.

## Fit rule (B, seeds 480-482)

Per k, medians over the three seeds; the reader is the lowest of the three.

- **Eligible**: types per 10k within 25% of the target's, and reader at 99% or more.
- **Pick**: among eligible k, fewest of the 12 T448 traits missed. Ties go to the smaller relative error in types,
  then the larger k. (The issue gives no tie order.)

## Verdict rule (issue #181)

Verdict seeds 800-804 at the picked k, B and A. A is held out: it takes no part in the fit. Medians of five seeds.

- **control-failed**: any verdict text under 99% recovery.
- **refuted**: no k brings B types within 25% with the reader at 99% or more (fit medians). No verdict seeds are run.
- **favored**: in both sections types within 10%, singletons within 10%, split share within 25%; median misses B at
  most 2 and A at most 3.
- **undecided** otherwise.

Also reported, deciding nothing: h2, gate measures, the 12 traits, split share, near-repeat excess, T518's
slot-regular shares. For the graph, A texts at seeds 480-482 per k are written after the verdict; they enter no rule.

## Abstaining

Seeds are not replaced or added. A text with no unambiguous spelling is recorded as undecodable and its k is not
eligible. Anything chosen after seeing results is labeled exploratory.
