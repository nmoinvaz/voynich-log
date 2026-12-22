# T482 plan: Pythagorean letter values and tetractys

Written before any group count or score was looked at. Only the parser's page and locus totals were checked.

## Hypothesis
A scribe building a diagram laid out its labels in Pythagorean number patterns: groups of 1, 2, 3 and 4 (the tetractys, sum 10),
or labels whose letters carried number values. Mechanism (15th-century scribe): the scribe counted out labels in a fixed
layout while drawing figures, so the counts per ring or per run of labels are chosen, not free.

## Two halves
1. Number values of letters. No alphabet key is established, so a Pythagorean letter-value sum cannot be computed.
   Verdict for this half: untestable. (Stroke tally per label already failed in T432, F488.)
2. Grouping in 1-2-3-4. Testable from the transcription's own structure. Everything below is about this half.

## Units, fixed now
* Diagram: a ZL3b page with $I=Z (zodiac) or $I=C (cosmological).
* Label locus: a locus whose type starts with `L` (Lz, L0, ...).
* Group: a maximal run of label loci in file order that starts at an `@` locus, or at an L locus whose predecessor in the file is
  not an L locus. A text locus (P, R, C) ends a run. Group size = number of label loci. Labels per diagram = sum of its group sizes.
* Word count of a label = non-empty pieces after splitting on `.` and `,` (markup, `[a:b]` alternatives and `@NNN;` codes resolved).

## Tests (three, fixed in advance)
A. Decad rings: D = number of groups whose size is exactly 10 (1+2+3+4).
B. Four-row diagrams: P = number of diagrams whose group sizes include 1, 2, 3 and 4 each at least once.
C. Staircase runs: W = number of 4-label windows inside a group whose word counts read 1,2,3,4 or 4,3,2,1.

Null for A and B (the "label counts shuffled across diagrams" rule): each diagram keeps its label total N and group count k;
its N labels are re-dealt into k groups uniformly over compositions (every group >= 1). 10,000 draws. p one-sided (>=).
Null for C: word counts shuffled within their group, 10,000 draws. p one-sided (>=).
Descriptive only, not scored: triangular-number group sizes (3, 6, 10, 15, 21), group-size table.

Alpha: .05 / 3 = .0167 per test (Bonferroni).

## Controls (run first, output kept even if failed)
* Positive: a synthetic ZL-format file with planted tetractys (decad groups in 40% of pages; 1,2,3,4 group sets in 40% of
  pages; staircase windows in 40% of groups), written to disk and read back through the same parser and tests. Pass: each
  test finds its plant at p < .0167 in at least 90% of 200 synthetic files.
* Negative: the same generator without plants. Pass: each test has p < .0167 in at most 5% of 200 files (null calibration).
* Power at half effect: planting into the real structure (half of eligible units), fraction of 200 runs with p < .0167.
  A test with power under 80% cannot refute; it can only be undecided.
If a control fails, report that and do not score the manuscript.

## Decision rule
* favored: any test has p < .0167 in ZL3b and p < .05 in IT2a (IT2a segments the same loci differently, so it is a replication,
  not an independent sample).
* refuted: no test has p < .0167 in ZL3b, and every test has power >= 80% at half effect.
* undecided: no test passes and some test has power < 80%.
* control-failed: a control fails; manuscript not scored.
* untestable: the letter-value half (no key).
Abstain (undecided) when ZL3b and IT2a disagree on pass/fail.
Anything run after seeing the scores is exploratory and labeled so.
