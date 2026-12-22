# T576 plan: does coupling follow how concentrated a table's openings are?

Issue #192. Written and committed before any T576 text was written or scored.

Not a blind design: the scribe, plaintext and target are T535's, and the hypothesis came from T571 (F645).

## Hypothesis (the scribe's process)

The cipher scribe has six tables on the desk, a deck and a short chart. After a word he looks at its last sign and, part of
the time, takes the next word's opening table from the chart instead of a card. If that table opens most of its spellings
with one sign, the next word's opening can be guessed from the last word's ending, whichever sign it is. So the coupling
should grow with the named table's opening concentration.

Strongest alternative: only openings with q matter (T571's reading), or neither share orders the arms.

## Opening shares, counted from the table data before any run

Opening concentration is 1 - H / ln 19, where H is the entropy (natural log) of the first glyph over a table's 46
spellings: 23 first halves (`prefix`) and 23 whole words (`unigram`), one count per spelling. 19 is the number of
distinct first glyphs over all six tables together (EVA glyphs as `t512_revised_tables.glyphs` splits them). The
denominator is the same for every table, so any common denominator gives the same Spearman rho. Edge-keeping revisions
never change a spelling's first sign, so both shares hold in every quire.

| Table | Cards (s 2) | Commonest openings | Distinct | Opening concentration | q share |
|---|---:|---|---:|---:|---:|
| alpha | 44 | q 19, o 5, ch 4, d 4, l 4 | 12 | 0.329552 | 19 of 46 (41.3%) |
| beta1 | 4 | o 23, q 3, d 3, y 3, s 3 | 13 | 0.360187 | 3 of 46 (6.5%) |
| beta2 | 1 | o 23, d 5, q 4, l 4, s 4 | 9 | 0.434853 | 4 of 46 (8.7%) |
| beta3 | 1 | sh 15, o 10, d 5, y 4 | 10 | 0.339106 | 3 of 46 (6.5%) |
| gamma1 | 1 | q 23, s 6, ch 4, d 4 | 10 | 0.427970 | 23 of 46 (50.0%) |
| gamma2 | 1 | o 24, d 4, a 4 | 10 | 0.427956 | 2 of 46 (4.3%) |

gamma1 and gamma2 differ by 0.000015. The rule uses the unrounded values, so gamma1 ranks above gamma2. The rho with the
two tied is reported beside it as a sensitivity check and decides nothing.

Both outcomes are reachable: the two shares rank the tables differently (beta2 is first by concentration and fourth by q
share; alpha is last by concentration and second by q share).

## Arms

T535 as is (six tables, s 2, h .4, f .08, r .05, q .70 in B and .50 in A). r2 is y gamma1, n alpha, l beta1, r beta1,
other beta3. r is the second commonest ending in T535 B seed 610 (3,848 words, after y 10,030; n 3,748, l 2,720).

- **Registered:** only the r entry changes, one arm per table: `r_alpha` ... `r_gamma2`. `r_beta1` is r2.
- **Descriptive:** `noy`, r2 with no y entry. After a word ending in y the scribe's chart is silent: the table lookup
  returns none, so he draws a card (in the plain and the habit paths). The reader is told, and weighs the tables after y
  by their card shares (q = 0 for that class only). Every other ending is unchanged. Implemented as `t565_fewer_tables`
  does for a chart entry that names a table off the desk.

The lookup wrapper is installed for every arm and passes all entries through in the r arms.

Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. `PYTHONHASHSEED=0`, `python3 -P -s -B`.
B seeds 860-864 (deciding), A seeds 860-864 (reported only). Arm machinery and q count: `t571_y_to_q.py`, imported.

## Controls, run first

1. The `r_beta1` arm at B seed 610 reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
2. The reader recovers at least 99% of the letters of every text, the control text and all 70 arm texts. No text is
   compared with the Voynich until all pass.

## Decision rule (issue #192)

Per arm, the measure is the median over B seeds 860-864 of the `gates.py` edge excess. Over the six r arms, rho_c is
Spearman's rank correlation of that median with opening concentration and rho_q with q share, ties given average ranks.

- **favored**: rho_c >= .8 and rho_c - rho_q >= .2.
- **refuted**: rho_c <= .2.
- **undecided** otherwise.

## Exploratory, decides nothing

T571's six y arms (already seen) against concentration. The A rhos.

## Abstaining

A failed control, an undecodable text or a text read under 99% gives **control-failed**: no verdict, and nothing is
compared with the Voynich. Seeds are not replaced or added. Anything chosen after seeing results is labeled exploratory.
