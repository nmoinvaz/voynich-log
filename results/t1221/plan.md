# T1221: recount of T582 (F672)

Issue #824. Rule: the issue body. Written and pushed before any count.

Runner surface-laptop-4, Python 3.10.0 standard library, one process, below-normal priority.
Solver `73d38a1c` (built per the standing rule; this task does not use it).
Data: `voynich-log/dl/ivtff/ZL3b-n.txt`, `voynich-log/dl/bible/Latin.xml`.

## What I already know

- I am the runner who recounted T575 (T1165, #768) in an earlier session. My notes from it hold
  T575's parse conventions, read from T575's code then: ZL word filter, paragraph starts, Latin
  `norm`, width scale and wrap. The blind pass here uses them from the start, so it is not blind
  to T575's layout.
- Before this plan I read results/t582/plan.md, t582.md, F672, F653, and the closing comments of
  #198, #682, #191, #768 and #772. #682 repeats T582's published numbers.
- There is no results/t582/README.md. I have not opened T582's JSON files or logs.
- I have not read T582's script.

## Order

1. Blind pass: T582's plan and t582.md, plus the notes above. Commit and push its counts.
2. Read T582's and T575's scripts and what they import. Adopt each unstated convention, list it in
   the unstated-steps table, and rerun. Judge these numbers.
3. Neither script is imported or run.

## Values and tolerances

Exact (match to the published digits):
- pair counts: B 58/180, A 13/48, Latin seed 0 (a) 57/223, (b) 54/223, and the section table;
- Jaccard and drop for B and A, section drops, section page counts;
- 1,189 chapters and the 60,000-word parse check;
- control gates, the two "inside" booleans and the verdict.

Draw-based (within 3 Monte Carlo standard errors, taken from my own draws):
- Each p (B, A, sections): |mine - T582| <= 3*sqrt(q(1-q)/2000) + 0.00005, q = my p.
  For orientation, at the published p this is B .0323, A .0224, biological .0263, stars .0237,
  text .0289, A herbal 0 (p = 1), A stars .0224.
- Arm mean, P5, median, P95, min and max of the drop, per arm: |mine - T582| <= 3*SD + 0.00005.
  SD is the standard deviation of the same statistic over 40 fresh sets of 20 seeds of my own.
- Detection counts (p < .05 and p < .01 of 20), per arm: |mine - T582| <= 3*SD, SD as above over
  the 40 sets. SD = 0 means the count must be equal.

Probability comparisons: Jaccard values are kept as exact fractions, so "shuffled drop >= observed"
is an integer comparison, and p < .05 is compared in integers. If the reviewed code compares floats,
I report both and judge the reviewed code's.

Reusing T582's seeds reproduces its draw stream, which is not an independent draw. The fresh sets
above, and a 200,000-draw p for Voynich B under another seed, are reported as the independent check.

## Verdict

supported: every exact value matches and every draw-based value is within tolerance.
refuted: one fails under the reviewed code's conventions, with a concrete case.
undecided: a check cannot run.

## Outputs

`scripts/t1221_*.py`; `results/t1221/` with plan.md, checks.csv, unstated.csv, README.md, run1/.
Two runs byte-identical. No decoding of the manuscript.
