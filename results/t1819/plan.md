# T1819 plan: reach the higher alignment table (build with a stop rule)

Written before any score of the new search was computed. No manuscript paragraph is aligned to a book. Only the recipe
section's layout is read, as in T1805.

## Unchanged from T1805 and T1813

`scripts/t1805_align.py` is imported as it is: the loader (`dl/ivtff/ZL3b-n.txt`, $I=S, 292 paragraphs), the books
(`results/t1805/entries_{antidotarium,circa}.csv`), the plants and their seeds (`<arm>:<book>:<seed>`, seeds 100-119),
the score (the dynamic-programming total under a head table counted from an alignment, r .5, a 20, b 0), the
block-permutation null and its seeds, 99 permutations with a stop at the 5th null at or above the observed score,
p = (1 + above) / (1 + done). "Found" means p <= .01.

## The new search (only change)

A search's score is the largest dynamic-programming total met in three phases. The true book and every null get the
same three phases. Each "climb" counts the table from an alignment, aligns, and repeats until the alignment is one
already seen (in any phase of this search), at most 100 rounds.

1. Shifted diagonals. Spans K = round(f n) for f in 1, .9, .75, .6, .5 and every integer offset s from 0 to
   max(J - K, 0): pairs (int(m n / K), s + m). Each diagonal is ranked by its own total under its own table, with no
   dynamic programming. The 8 best of each span are climbed. Ties go to the lower offset.
2. T1813's 64 starts (`scripts/t1813_search.py`), climbed as there.
3. Block shifts. 40 times: take the best alignment so far, pick L consecutive pairs (L uniform in 5..half the pairs),
   move their paragraphs by d (uniform in 1..30, either sign), drop moved pairs that leave the section and unmoved
   pairs that would break the order, and climb. Generator seeded `1819:kick:<n>:<J>` afresh for every search.

A null's search stops as soon as it reaches the observed score. This does not change any count.

The search is given no true pair and no planted table. It does use the shape every T1805 plant has and the hypothesis
assumes: the book lies on a stretch of consecutive paragraphs at an unknown offset. For a clean copy (whole book, no
length noise, no lost sheet) the span-1 diagonal at the planted offset equals the true pairs, so phase 1 contains that
alignment by enumeration. It still has to be ranked among the 8 best of its span without being told. Reaching the
true-table score on clean plants is therefore not evidence that the search could climb there from a wrong start; the
clean arm mainly tests whether the score then beats the nulls under the same search.

## Order, controls and stop rule

1. Positive control: clean plants only, seeds 100-119, both books. Bar: found in at least 18 of 20 for each book. All
   40 are run and counted.
2. Below 18 for either book: verdict control-failed. Stop. No forecast arm is run and no forecast file is written.
3. Only if both reach 18: the fillers-only arm (negative control, bar: found in at most 1 of 20), the abridged plants
   (k 1, .75, .5 by s .3, .6) and the drifting habit (.67 .5 and .9 .5; negative, at most 1 of 20), same seeds and
   search, written to `results/t1819_forecast.md` with sections Gate dry run, Strongest competitor and Weakest effect
   (each level over its 20 seeds). A level is usable if at least 16 of 20 plants are found and each negative arm in at
   most 1 of 20.

Verdict on the hypothesis (a higher-reaching search finds the planted copies in both books): supported if both books
reach 18, control-failed otherwise. There is no verdict on the manuscript. The run abstains (undecided) if a check
below fails.

## Checks

- Every plant's score must be at least T1813's (`results/t1813/clean_trials.csv`), since T1813's starts and rounds are
  a subset. A lower score is a bug: stop.
- The clean arm is run with PYTHONHASHSEED=0 and again with 1; the outputs are compared byte for byte and exit codes
  captured. No value depends on set order.
- Reported per plant beside the result: the score against T1813's and against the true-pairs table's
  (`results/t1805/diag_clean.csv`, read only after the run). Post hoc only: the best score after each phase.

At most 2 worker processes at nice 10.
