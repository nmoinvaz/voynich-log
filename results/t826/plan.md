# T826 · Where recurring three-word strings fall in a line

[Issue 429](https://github.com/nmoinvaz/voynich-log/issues/429), frozen at `bdf9af58`.
The T790, T805 and T824 counts are known. No observed distance has been measured.

## Sample and statistic

Use T790 V0 as read, separately for each transcription. B decides. A is descriptive.
Recover the occurrence keys from T824 and keep every copy, including overlaps.
A repeated triple has a partner on another page of the same cell. Use the line
after T790 filtering. A triple starting at zero-based word j in n words has
relative midpoint u = (j + 1.5) / n. This measures word position, not physical distance.

Average the absolute differences of u across unordered copies of the same triple
on different pages. Average these means equally across distinct triples to get D.
Use exact integer scaling for positions and pair weights so ties count exactly.
The null assigns each page's observed list of u uniformly to its repeat slots,
independently across pages. It preserves all positions, copies and singleton pages.
Use (1 + number of shuffled D at or below the tested D) / (1 + number of shuffles).
Report the null mean minus D and the one-sided p after the gate passes.

## Controls before any observed D

* Reproduce T790 counts and X, T805 B distinct counts and T824 shared slots.
  Reconcile the recovered copies to T824. Check the complete permutation
  distribution of a toy with duplicates, ties and a singleton page against
  an independent rational calculation. Deliberately break weighting and tie handling.
* For the B gate, sort page inventories of string IDs and positions independently.
  Never supply real string-position links to an assignment or a test. Use 100 fresh
  uniform negative assignments and 100 fresh planted assignments per reading.
  In a plant, select each distinct string independently with probability .75.
  Give each selected string a single uniform rank key shared by all its occurrences.
  Give each other occurrence an independent uniform key. Sort within each page
  with independent random tie breaks and assign that page's sorted positions.
* Use Python Random with integer seed 826000000 + 100000r + 10000c + 1000a + i.
  Reading r is 1 for ZL3b, 2 for IT2a. Cell c is 1 for B, 2 for A. Stream a is
  1 for negative assignment, 2 for its null, 3 for plant assignment, 4 for its
  null, 5 for the observed test. Trials i are 1 through 100, or 0 for observations.
  Sort pages and strings lexicographically. Start every shuffle from sorted positions.
* Test each synthetic assignment against 999 shuffles at p <= .05. Require
  at least 80 plant detections and at most 10 negative calls per 100, separately
  in **both** B readings. Commit reproductions, toy checks and gate outputs before
  any observed D. If either gate fails, report untestable and stop for both cells.

## Decision and coverage

After a pass use 9,999 shuffles per cell. Supported if both B p values are at most
.05, undecided if only one is, refuted at the gated size if neither is. No combined p.
Word-specific positional preferences could also align repeats.

Report how many slots have another distinct position available on their page.
Report pages with one repeated occurrence, and the fraction W of D's pair weight
fixed by two singleton endpoints. The movable contribution lies in [0, 1-W].
This conservative bound and the counts require no observed distance. After a pass,
also show the fixed contribution and resulting bounds on D. Verify output bytes.
