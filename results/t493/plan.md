# T493 plan: tables used in turn, counted by whole word

Written before any scoring.

## Process under test (a scribe's physical process)

The scribe keeps n tables, the same strip of spellings read from n different starting marks (or n slips cut from one
sheet). For each whole word he takes the next table in turn, and spells every unit of that word from it. At the start
of a line (or paragraph, or page) he goes back to table 0. A word's table is its word position mod n from the restart.
No segmenter is involved: the unit scored is the whole written word (its glyph string).

## Statistic

- Layouts A and B from T325 `build` on ZL3b (paragraphs of lines of words), as in T472.
- Position: words since the restart, counted per line, per paragraph, per page. Class = position mod n, n = 2..26.
- IC(n) = same-word-type pairs inside classes / all pairs inside classes, all pages pooled (tables are global).
- Null: words shuffled inside each paragraph, 1000 shuffles (200 in controls). A shuffle swaps words only among slots of the
  same line role (first word of line, middle, last), so the line-edge register is kept. The plain within-paragraph shuffle
  is reported as a check on the Voynich.
- z_L(n) = (IC(n) - null mean) / null sd.
- Guard: D(n) = IC(n) - mean IC(m), m in n-3..n+3, m != n, 1 <= m <= 29. z_G = z of D(n) against the same shuffles.
  A smooth layout effect gives large z_L and z_G near 0. A cycle gives a spike at n.

## Strongest alternative

No tables. Local repetition, line-edge register, junction effects and page vocabulary lift IC at every n alike.
The guard separates that from a spike at n. A second alternative is tables used in turn per unit (T472), not per word;
a word-level cycle would then be diluted for words of two units. This test does not exclude it.

## Controls, run first, output kept even if failed

1. Positive: Naibbe plaintext words (units from the T420 parse of its ciphertext, as in T472), each word respelled from
   the T472 amendment-1 strip (six Naibbe tables of 23 spellings in a row, 138 per role). Table k starts at
   floor(k*138/n) + a random phase; tables are in random order; word at class c uses table order[c]. The whole word
   (all its units) uses that one table. Poured into the real line and paragraph shape of A and of B (a random window of
   the Naibbe stream). n in 2, 3, 6, 13; restart at line, paragraph, page; 8 replicates per cell.
   Detected = z_L > 4 and z_G > 4 at the planted n, at the matching restart (the same rule that favors the hypothesis).
   A restart level is testable only if >= 90% detected at all four n in both layouts, and false alarms are <= 5%.
2. Negative: original Naibbe words (tables by chance) and a one-table respelling (n = 1), poured into the same layouts,
   24 replicates per layout and kind (48 per kind). False alarm = any z_L > 4 and z_G > 4 at any n 2..26 at the level
   (z_L alone and z_G alone also reported). Pass: <= 5%.
3. Limits: n above 13 is not planted (the strip holds 23 spellings per table, and n > 23 gives repeated tables). Word
   position classes at n above the typical line length are empty in the line restart. The Naibbe parse is exact here
   (true words), the Voynich word boundaries are the transcription's.

## Decision rule (fixed now)

- Favored: some testable restart level and n with z_L > 4 and z_G > 4 in both A and B.
- Refuted: controls pass at the level, and no n has z_G > 2 in A or in B at the level. (Spec: "no z_G > 2 anywhere".)
- Undecided: anything between (z_G in 2..4, or a hit in one language only). Hits are reported by level and n.
- Control-failed: no restart level passes the control. The Voynich is not scored.
- A z_L > 4 without a z_G spike is a layout trend, not support.

## Exploratory (labeled as such if run)

Other neighbor windows for the guard, other offset schemes, n above 26, per-page-hand splits.

## Amendment 1 (before any scoring)

The z_G > 2 refutation bar is hit by chance: with 25 n values, 2 layouts and the testable levels, one-sided z_G > 2 is expected
in about 2.3% of cells. The verdict code applies the rule as written (any z_G > 2 anywhere at a testable level blocks
"refuted" and gives "undecided") and prints the count of cells with z_G > 2 next to the chance expectation.
