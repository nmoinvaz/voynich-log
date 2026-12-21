# T450 plan (written before any scoring)

Hypothesis. A text built the way Lull's Art builds it (words are cells of the Tabula generalis, or fixed-order letter combinations read off the rotating figure) has the Voynich's slot traits (edge MI, halves MI, end lock) because every cell has a fixed letter order and a fixed t position. It misses vocabulary size (types per 10k) because the table holds at most 1,680 cells.

Source. See sources.md: column bcd from the Ars generalis ultima translation, other 83 columns by letter substitution (assumed). 9 letters + t = 10 symbols; mapped one to one.

Generators (word = tuple of symbols; 150,000 words; seed 450; each poured into the Voynich A and B layouts by T448's `scorecard.wrap_into`, stream used whole, as for Timm):
- TableSeq (PRIMARY): columns in rotation order bcd, bce ... hik, cells in order, cycling. This is Lull's own procedure ("first camera, then the second ... then the next column").
- TableCol: random column, its 20 cells in order.
- TableRand: each word one cell drawn uniformly from the 1,680 table positions.
- FigRot: the 84 three-letter headings in rotation order, cycling.
- FigRand: a random 3-letter heading.

Competitors, recomputed in the same run with T448's code: Timm's generator; plain Bible Latin (the scorecard's "Latin") and plain Pliny (descriptive). Measure: T448's 12 traits, same bands.

Controls, run first, output kept even if failed:
1. Table reproduction. The table is built two ways: (a) column bcd transcribed from the source plus letter substitution; (b) Platzek's rule (choose 3 of the 6 elements B C D b c d, letters before t then after t, each group in alphabetical order). The two must give the same 84 x 20 cells. Count distinct cells in the table. Then each table generator's output (150,000 words) must contain exactly that set of distinct cells, and each figure generator exactly the 84 triples. Eco's fact: BCTB occurs in 7 columns.
2. Harness reproduction. Recomputed Voynich, Bible plain and Timm traits must equal T448's stored values (t448.json) to 1e-9.
If control 1 fails: report, do not score the Voynich. If control 2 fails: report, verdict control-failed.

Decision rule (fixed now). misses(x, L) = traits of 12 outside the band around Voynich L. Timm: A 7, B 4 in T448 (recomputed). Plain Latin = Bible plain.
- Favored: TableSeq misses <= Timm's in both layouts.
- Refuted: every one of the 5 variants misses >= Bible plain's in both layouts.
- Else undecided. (Favored by a non-primary variant only is reported as undecided with the variant named.)
- Abstain (undecided, no score) if the table cannot be built or control 1 fails.
Prediction check, descriptive: TableSeq matches edge, halves and MF in each layout, and misses types.
Anything beyond the above is exploratory and labeled.

Weakness known up front. Fixed cells repeated in a fixed cycle (TableSeq) will give a period-1,680 repeat structure; that is part of the hypothesis as stated (Lull's procedure), not a tuning choice. The other four variants are the check on that.

## Amendment (after the first run crashed, before any trait of any text was read)
The Fig variants have only 3-sign words, and T448's halves trait needs words of 4+ signs (division by zero). Rule added: an undefined trait counts as a miss. Applied to all texts alike (only the Fig variants trigger it).
