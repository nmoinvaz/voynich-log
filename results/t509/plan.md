# T509 plan: T497's B setting on fresh seeds with T504's reader

Issue #125. Written and committed before any T509 run.

This test was designed after T497's and T504's scores were seen. It is not a blind design. T504 also
found, after its run, that its reader recovers 99.49% to 99.56% of T497's B texts. The deck exponent
s 2 was fitted on B's h2 (T490), so h2 is reported and does not count.

## Hypothesis
The B scribe's heavily favored deck (s 2), with 6% of words run together, gives B's one-off words,
their splits into common words and its low h2 together.

## The scribe
He has the Latin Bible on the desk, the six Naibbe tables, chart r2 and a 52-card deck in which one
table's cards heavily outnumber the rest. He draws a fresh card at each line start. Writing quickly,
he now and then runs a cipher word into the one before it.

## Setting, fixed
- T497's B setting unchanged: chart r2, q .70, m .25, fixed card order, s 2, f .06.
- Plaintext: the first 56,000 letters of `vx.bible("Latin")` (the first 60,000 words, Genesis on),
  poured into the Voynich B paragraph layout.
- Seeds 480 to 484, not used before. Nothing is chosen or fitted.
- A is not rescored.

## Reader, fixed
T504's reader, imported from `scripts/t504_deck_fusion.py` without change. He knows the key: deck,
chart, q, m and f.

## Controls, run first
1. The code reproduces T497's B f = .06 texts (seeds 1 to 5) byte for byte.
2. The reader recovers at least 99% of the plaintext letters on **every** seed 480 to 484.

If either fails, the verdict is control-failed and nothing is scored against the Voynich.

## Rule
Medians of seeds 480 to 484, against Voynich B (ZL paragraph text).
- Favored: singletons within 10% (relative; Voynich 67.9%), split share within 25% (relative;
  Voynich 41.2%) and median T448 misses at most 4.
- Refuted: median split share under half of Voynich's.
- Otherwise undecided.

Also reported, deciding nothing: h2, the `gates.py` measures (edge MI excess, singletons, H1, h2),
line reset, length CV, near-repeat and the T448 traits.

## Abstaining
A failed control gives no verdict. Seeds are not replaced or added. Anything chosen after seeing
results is labeled exploratory.
