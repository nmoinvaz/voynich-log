# T724 plan: after a plant stem, which word does the restart pair with?

Written and committed with the power gate (`gate_ZL3b.json`, `gate_IT2a.json`), before any observed seven-pair count for the three partners. The post-stem partner's count on ZL3b was seen in T721 (49 against 31.4). The openers' counts (ii) and (iii) were not computed. Computed so far: the fixture, the unit inventory and the exact expectations (E) of each partner, and plant trials on exchanged data.

## Question

T721: the first word after a plant stem pairs with the first word after the stem above, as line openers do. Does the scribe glance at the nearest restart above, recall where the line above began, or repeat his own line's opening habit?

## Units and partners

Units are T721's post-stem pairs, unchanged (the script checks the rows equal T721's): consecutive lines of one paragraph on one page, both split by a ZL <-> gap. 452 units on 87 pages on ZL3b, 465 on 90 on IT2a. The lower word is the first word after the first split of line n+1. Classes are T658's 12 first-glyph classes. The upper word is, per partner:

| Partner | Upper word |
|---|---|
| (i) post | first word after the first split on line n (T721) |
| (ii) open | first word of line n |
| (iii) own | first word of line n+1, the same line |

## Statistic

T721's: the seven-pair total (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh, upper then lower) with the lower words exchanged among the units of the same page, exact `t705_break.expected`, 10,000 exchanges, `Random(724)`, upper-tail p = (1 + number of draws at or above the observed total) / 10,001. The simulated mean must match the exact total within four standard errors. O/E interval: 2,000 whole-page bootstrap draws, `default_rng(724)`, percentiles 2.5 and 97.5.

## Power gate (run first)

For each partner separately: 20 fresh exchanges of the real units, each pushed by T708's plant to a total of round(1.37 x exact E). Detected when p < .05 against that partner's exchange null. A partner detected in fewer than 16 of 20 is untestable. Gate run on ZL3b and IT2a. No observed total is computed in the gate.

## Verdict (ZL3b, primary)

Applied in this order, only if all three partners are testable (else untestable).

| Verdict | Rule |
|---|---|
| glance | (i) above expectation at p < .05, and neither (ii) nor (iii) |
| recall | (ii) above expectation at p < .05 and its O/E at least (i)'s |
| own-line | (iii) above expectation at p < .05 |
| mixed | anything else |

IT2a is scored the same way beside and does not change the ZL3b verdict.

## Beside

Line n's opener under line n+1's opener on the same units (T658's pairs on this subset, same exchange), as a fourth row. The same-glyph table for each partner and for the openers.

## Fixture

T721's fixture; a toy set of lines checks every unit's three partners and lower word against a hand-written list and against T721's post rows; nine verdict cases; the 16-of-20 threshold. `--mutate=own` (the own partner taken from line n), `strict` (recall needs a strictly higher O/E) and `cut` (15 of 20) each fail it.

## Run

`scripts/t724_run.sh gate`, commit, then `score`, then `report`. One process at nice 10.
