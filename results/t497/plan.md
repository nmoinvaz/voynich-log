# T497 plan: fusion on T490's decks

Issue #113. Written before any T497 scoring.

## The scribe
As T489: the Latin Bible (first 56,000 letters, Genesis on), the Naibbe tables, chart r2, m .25, fresh
card at line starts, q .50 (A) and .70 (B). Writing quickly, he now and then runs a cipher word into
the one before it. The B scribe's deck is T490's: more alpha cards.

## Hypothesis
Too few joined words split into two common words because the cipher has too few common word types. A
concentrated deck should raise the split share.

## Step 1, reported first
The share of tokens in types used 5 or more times: the saved T489 texts (f = .06, five seeds) and the
T490 texts against Voynich A and B.

## Decks
T490's fit, one rule for both languages (deck closest on h2 in characters):
- B: fixed order, s = 2 (alpha 44, beta1 4, the other four 1 each).
- A: s = 0, Greshko's deck. So the A grid is T489's A grid.
The reader knows the deck, so his table priors follow it.

## Choosing f
Grid f = 0, .03, .06, .09, .12, .18. On A, seed 461, T489's rule: among passing rates that keep both
h2 within .15, the smallest sum of relative distances of singletons and split share. B is held out.

## Controls, run first
1. f = 0 text is byte-identical to T490's saved texts (A and B, seeds 1 to 5), and A at f = .06 to
   T489's saved texts.
2. The reader recovers at least 99% of the letters on A and B at every f. A rate failing in either is
   dropped. If every f > 0 fails: control-failed.

## Rule
B at the chosen f, medians of seeds 1 to 5.
- Favored: singletons within 10% of Voynich B, split share within 25%, both h2 within .15 bit.
- Refuted: B's split share (seed 461) stays under half of Voynich B's at every passing f.
- Otherwise undecided.

## Already seen
- A uses T489's deck, so the A choice is known in advance: f = .06.
- T489 B reached a split share of 22% at f = .06, already over half of 41%, so the refutation could
  only trigger if the new deck lowers it.
- T490: the B deck puts 86% of tokens in 5+ types (Voynich 76%) and has 46% singleton types, so it
  starts further from the singleton target than T489 did.
Anything chosen after seeing results is labeled exploratory.
