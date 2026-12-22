# T752 · FSG and Currier pair ratios on T658's footing (#355)

Written and committed before any gate or score run. The gate is committed before any manuscript
value except the ZL reproduction, which is T658's published number.

## Question

T742 scored the seven opening pairs in FG2a and CD2a under a page exchange and found O/E near 1.7.
That null does not hold a line's place in its paragraph fixed, so it is not comparable with T658's
within-paragraph 1.37. Score all five readings the way T658 did. If the pairs are one habit,
every reading lands near ZL's 1.37.

## Units, statistic, null (T658)

* Readings: ZL3b-n, IT2a-n, GC2a-n, FG2a-n, CD2a-n. Lines come from T742's loader
  (`t742_pairs.load_lines`): EVA readings through T328's reader, native alphabets through T442b's
  map on the first unit of a line-initial token.
* Paragraph: a run of loaded lines, new when the page changes, a line carries the start flag, or
  the line above carries the end flag (T343's rule). Each line is its first-glyph class
  (`t658_screen.classify`, twelve classes). A paragraph is the string of its line classes.
* Statistic: count of adjacent line pairs inside paragraphs that are one of the seven pairs
  y>o, y>d, o>q, d>q, s>q, q>ch, q>sh.
* Exact expectation: `t658_screen.means`, summed over the seven pairs.
* Null: `t643_order.shuffled`. First, second and last line of each paragraph stay, the middle
  lines are shuffled. 10,000 draws per reading, `Random(752)`. p is (1 + draws at or above the
  observed total) / 10,001. O/E is observed over exact expectation.
* Interval: 2,000 whole-page bootstrap draws, `numpy.random.default_rng(752)`, 2.5 and 97.5
  percentiles of the ratio of summed observed to summed expected (T721's `bootstrap`).

## Reproduction first

ZL3b through this code must give T658's paragraph strings (`t658_screen.load(path, False)`), the
seven counts 94, 114, 130, 119, 75, 63, 52 (total 647), the seven expectations in
`results/t658/tables.md` to six decimals, and O/E 1.370. Any difference stops the run.

## Gate (T739's binomial plant)

Per reading, with n adjacent pairs and E the exact expectation, 20 trials:

* fresh data: one null draw (middle lines shuffled);
* goal: Binomial(n, min(1, 1.37 E / n));
* plant: swap two middle lines inside a paragraph at random, keep the swap if it moves the total
  toward the goal without passing it, until the total equals the goal. The first, second and last
  lines and every paragraph's inventory are checked unchanged;
* detected: the plant completed and its total is at or above the cut, the smallest total whose
  null tail is under .05.

A reading is testable if it detects in at least 16 of 20. T708's exchange plant moves lower words
among rows of a page, which would break T658's fixed lines, so the goal is T739's and the move is
within-paragraph. Fresh unplanted draws at or above the cut are counted as false positives.

## Rule, fixed before running

* Same habit: every reading is testable, its interval contains ZL's point (O/E 1.370) and its
  lower bound is above 1.
* Differs: any testable reading fails either condition; report which, and which condition.
* Undecided: no testable reading fails, but one is untestable.
* Exploratory. No claim beyond the footing.

## Checks that are descriptive

* Each reading's observed total against T742's (same adjacent pairs, so equal).
* Per-pair O/E for each reading.
* T742's page-exchange O/E beside the paragraph-exchange value.
* GC2a: T658 counted 629 through its own render path. T742's native path gave 644. Both shown.

## Data

dl/ivtff is not on dh170. FG2a-n, CD2a-n and GC2a-n were fetched from the URLs in
`sources/ivtff.csv` into a new empty directory and moved to `dl/ivtff` after their sha256 matched
the column there. ZL3b-n and IT2a-n were copied from `voynich-research/voynich_20261028/data`, sha256
checked against the same file. `dl/` is not tracked.

## Run

`scripts/t752_pairs.py` with phases fixture, gate READING, score READING, report. `scripts/t752_run.sh`
launches one phase and writes `done.PHASE_READING.txt`. Mutants (`--mutate=all|first|pair|tail|plant|boot`)
must fail the fixture.
