# T571 plan: does r2's coupling ride on sending y to a table that opens with q?

Issue #187. Written and committed before any T571 text was written or scored.

Not a blind design: the scribe, plaintext and target are T535's, and the hypothesis came from T570 (F640).

## Hypothesis (the scribe's process)

The cipher scribe has six tables on the desk and a deck. After a word he looks at its last sign and, part of the time,
takes the next word's opening table from a short chart instead of a card. After y the chart (r2) says gamma1. If the
junction coupling rides on q, it is because y is his commonest ending and gamma1 opens many of its spellings with q.
Then another q-heavy table after y (alpha) keeps the coupling, and a q-poor table (any beta, gamma2) loses it, however
many cards that table holds.

Strongest alternative: the coupling comes from how far the named table is from what the deck would give anyway. At s 2
the deck is alpha 44, beta1 4, and one card each for beta2, beta3, gamma1, gamma2. On that reading y to alpha loses
coupling and y to a one-card table keeps it, whatever it opens with. The two readings predict opposite results for
alpha and for gamma2, beta2 and beta3.

## q-opening shares (counted from the table data before any run)

First-half (`prefix`) and whole-word (`unigram`) spellings, 23 letters each, from `naibbe_tables.csv`. Edge-keeping
revisions never change a spelling's first sign, so the shares hold in every quire.

| Table | Whole words opening q | First halves opening q | Both | Share | Cards (s 2) |
|---|---:|---:|---:|---:|---:|
| alpha | 16 | 3 | 19 of 46 | 41.3% | 44 |
| beta1 | 1 | 2 | 3 of 46 | 6.5% | 4 |
| beta2 | 1 | 3 | 4 of 46 | 8.7% | 1 |
| beta3 | 0 | 3 | 3 of 46 | 6.5% | 1 |
| gamma1 | 16 | 7 | 23 of 46 | 50.0% | 1 |
| gamma2 | 1 | 1 | 2 of 46 | 4.3% | 1 |

No second-half (`suffix`) spelling opens with q in any table. The T570 note's counts (gamma1 23, alpha 19, betas 3 or
4) are confirmed.

## Arms

T535 as is (six tables, s 2, h .4, f .08, r .05, q .70 in B and .50 in A), with only r2's y entry changed. One arm per
table, named by that table. The gamma1 arm is r2 itself. The other entries stay n alpha, l beta1, r beta1, other
beta3. The reader is told the chart in use. Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000
letters used. `PYTHONHASHSEED=0`, `python3 -P -s -B`. B seeds 840-844 (deciding), A seeds 840-844 (reported only).

## Controls, run first

1. The gamma1 arm at B seed 610 reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
2. The reader recovers at least 99% of the letters of every text, the control text and all 60 arm texts. No text is
   compared with the Voynich until all pass.

## Decision rule (issue #187)

Per arm, the measure is the median over B seeds 840-844 of the `gates.py` edge excess. rho is Spearman's rank
correlation of that median with the q-opening share over the six arms, ties given average ranks. keep is the alpha
arm's median divided by the gamma1 arm's.

- **favored**: rho >= .8 and keep >= 80%.
- **refuted**: keep < 60% or rho <= .2.
- **undecided** otherwise.

A tie between beta1 and beta3 (3 of 46) caps rho just under 1.

## Abstaining

A failed control, an undecodable text or a text read under 99% gives **control-failed**: no verdict, and nothing is
compared with the Voynich. Seeds are not replaced or added. Anything chosen after seeing results is labeled
exploratory.
