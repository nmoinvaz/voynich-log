# T1813 plan: a harder search for the pharmacopoeia alignment (build with a stop rule)

Written before any score of the new search was computed. No manuscript paragraph is aligned to a book. Only the recipe
section's layout is read, as in T1805.

## Unchanged from T1805

`scripts/t1805_align.py` is imported as it is: the loader (ZL3b-n.txt, $I=S, 292 paragraphs), the books
(`results/t1805/entries_*.csv`), the plants and their seeds, the score, the block-permutation null and its seeds, the
99 permutations with a stop at the 5th null at or above the observed score, and p = (1 + above) / (1 + done).
"Found" means p <= .01. The score setting is T1805's dev choice, r .5, a 20, b 0, not retuned.

## The new search (only change)

- 64 starting alignments, the same for the true book and every null.
  - 33 diagonals: the copy taken as spanning n, .75 n or .5 n paragraphs, at offsets 0, .1, ... 1 of the slack.
    T1805's nine starts are among them.
  - 31 random monotone alignments: a size drawn between n/2 and n, then that many entries and paragraphs at random,
    both sorted. Generator seeded `1813:start:<n>:<paragraphs>`.
- From each start: count the head table from the pairs, align by dynamic programming given the table, and repeat until
  the alignment is one already seen (a fixed point, a cycle, or another start's path), at most 100 rounds.
- The score is the largest dynamic-programming total met on any round of any start. Where the table has stopped
  changing this is the score of the fixed point. Ties keep the first.
- A null's search stops as soon as it reaches the observed score. This does not change any count.

The table estimate carries pseudocounts, so a round need not raise the score; hence the maximum over rounds.

## Order and stop rule

1. Clean plants only (whole book, no length noise, no lost sheet), seeds 100-119, both books. This is the positive
   control. Bar: found in at least 18 of 20 for each book. All 40 are run and counted.
2. If either book is below 18, stop and report: the design is dropped. No forecast arm is run.
3. Only if both reach 18: the fillers-only arm (bar: found in at most 1 of 20), the abridged plants (k 1, .75, .5 by
   s .3, .6) and the drifting habit (.67 .5 and .9 .5) with the same seeds and search, written to
   `results/t1813_forecast.md` with sections Gate dry run, Strongest competitor and Weakest effect. A level is usable
   if at least 16 of 20 plants are found and each competitor and the fillers arm in at most 1 of 20.

The task has no verdict on the manuscript. A failed positive control is reported as control-failed.

## Checks

- Every plant's score must be at least T1805's (`results/t1805/control_trials.csv`), since T1805's starts and rounds
  are a subset. A lower score is a bug: stop.
- The run is repeated with PYTHONHASHSEED=1 (the first with 0) and the outputs compared byte for byte. No value
  depends on set order.
- Post hoc only, reported beside the result: how many plants reach the score of the true-pairs table
  (`results/t1805/diag_clean.csv`).

At most 2 worker processes at nice 10.
