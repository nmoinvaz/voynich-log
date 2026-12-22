# T562 plan: dose test of the lift between prefix and suffix halves

Issue #178. Written and committed before any T562 text was generated or scored.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, six tables and a deck of cards on the desk. He writes one table entry at a time,
as one whole word or as a prefix half and a suffix half. Between two entries he looks at the glyph he has just written
and lifts his pen by it (p_f .85 after a final glyph, else p_o .3). Between the two halves of one entry he lifts by
habit, without looking, with chance p_h. If that inner habit drives edge coupling, then raising p_h alone, on the same
tables and deck, raises edge coupling, R and split share together.

## Arms

T557's arm "between", `scripts/t557_lift_boundary.py`, imported and not edited. p_f .85, p_o .3, p_h in
{0, .05, .1, .2}. Every dose runs on seeds 770-774 in A and B, so each seed gives a matched set of four texts. The
seed fixes the tables, deck and pen draws. The texts are not token for token identical: line width follows the expected
number of spaces, so line breaks move with p_h. Nothing is fitted.

## Controls, run first

1. p_h 0 on seed 680 reproduces `results/t546/cell/{B,A}_seed680` byte for byte, lines and layout.
2. p_h .1 on seed 750 reproduces `results/t557/between_{B,A}_seed750` byte for byte, lines and layout.
3. The reader recovers on those four texts the share of letters recorded in `t546.json` and `t557.json`.
4. T518's three classifier controls pass.
5. The reader recovers at least 99% of the letters on every text.
6. On every text no spelling is shared between letters on any table and no entry has a changed edge.

Any failure: control-failed. A failure of 1-4 stops before any dose text; the Voynich is not scored.

## Rule (issue #178)

For each section, Spearman's rho between p_h and each measure over the 20 (dose, seed) points, ties given their mean
rank. The measures are:

- **edge**: edge MI excess between words within lines, `gates.edge_excess`, in bits (the headline edge of T546 and T557);
- **R**: T448's R trait, edge coupling over within-word coupling;
- **split share**: share of one-off word types that split into two words, as in T546 and T557.

Verdict:

- **favored**: rho > .7 for all three measures in both sections;
- **refuted**: rho < .3 for edge in either section;
- **undecided**: otherwise;
- **control-failed**: a control fails.

rho for T448's own edge trait is also reported. It decides nothing. If it would change the verdict, the report says so.

## Can the evidence go both ways?

Yes, but this is not a blind design. T557 already showed, across different seeds, that p_h .1 gives higher edge, R
and split share than p_h 0, so a rise is expected. Still unknown: whether each rises steadily over four doses within
matched seeds, or whether edge levels off or falls at p_h .2.

A favored verdict says the inner lift moves these three in this scribe model. It does not say the model matches the
Voynich, or that the manuscript was written this way.

## Settings

T546's: r2, m .25, fixed card order, s 2, edge-keeping strict quire revisions r .05, card habit h .4, f 0, q .70 (B)
and .50 (A). Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
`PYTHONHASHSEED=0`, `python3 -P -s -B`, two processes under `nice -n 10`.

## Also reported, deciding nothing

Per dose, section and seed: edge (both), R, split share, singletons, types per 10k, word-length CV, the 12 T448 traits,
reader accuracy. Within-seed change from p_h 0 to .2. All scored texts are saved in `results/t562/`.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.
