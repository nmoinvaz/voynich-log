# T1631 plan: does the scribe copy the twin form he sees in the line above?

Written before any twin list, form above, share or p-value was computed. Measure only; no decoding.

## Question and the two accounts

A scribe writing line n can see line n-1. Copy account: a word's choice between twin forms
(ch/sh, o/qo, t/k) follows the form of the same pair in the word just above more often than the page's
mix and the line drift explain. Place account: the choice is set by the word's place on the line and
the page's habit; the word above adds nothing.

Favors copy over place: agreement between a token and its vertical partner exceeds what a partner
taken from a random other line of the same page gives, which keeps the page mix and line drift.
Refutes copy: no excess beyond that null. Can the data deliver both outcomes? Yes: the null sets the
no-copy level and the planted control shows a 10% copy is detectable at this sample size.

## Data and parse (data folder DL given on the command line)

* IT2a (`DL/ivtff/IT2a-n.txt`) decides. ZL3b (`DL/ivtff/ZL3b-n.txt`) is exploratory. GC2a is not used.
* Records: `<page.line,Xp>` with X in `@ + * =` and locus type `P` (any label letter: P0, Pb, Pt...).
  Other loci (labels, rings, radials) are ignored.
* Paragraph: starts at a `@` or `*` record, at a text carrying `<%>`, or at a page change. The line
  directly above is the previous paragraph line in the same paragraph, in file order (label lines
  between are skipped).
* Markup: tags `<...>` removed except `<->` and `<~>` (drawing gaps), which are read as spaces. `<$>` and `<%>` are removed. `.` and `,` (uncertain space) are spaces. ZL `[a:b]` takes the first
  alternative. `{..}` keeps its content. A word with any character outside a-z after this (`?`, `!`,
  `@NNN;`) is dropped before positions are counted.
* Glyph units: `cth ckh cph cfh ch sh` are one unit each; every other character is one unit.
* Eligible line: at least 4 words after dropping. Rightwardness r = index / (words - 1), 0-based.
  Mid-line = neither first nor last word. Only mid-line tokens enter pairs, in the lower line and in
  the line above (line-edge forms are a separate effect, T059).

## Twin pairs (choice of the plan, from type counts alone)

Counted on mid-line tokens of eligible lines of the source, per transliteration. A twin pair is two
word types differing only in the stated glyph, each with at least 30 mid-line tokens.

* ch/sh: unit sequences equal except the first unit, ch (A) against sh (B).
* o/qo: one type starts with unit o (A) and the other with q + o (B), rest equal.
* t/k: unit sequences equal except one position holding unit t (A) against unit k (B).

Within a class, a type that is A in one pair and B in another (t/k words holding both) is dropped from
that class. A type with several twins swaps to the first twin in sorted order when a copy is planted.
A type may be in two classes (for example `otaiin`: o/qo and t/k). Classes are scored separately; the
pooled statistic counts such a token once per class. The list goes to `results/t1631/twins.csv`
(source, class, A type, B type, mid-line counts) and its sha256 is logged in `stamp.txt` before any
form above is computed.

## Vertical pair

For a lower token (mid-line token of a type in class C's list), take the mid-line tokens of class C
(either form) in the line directly above; the partner is the one with the smallest |r_lower - r_above|
among those with difference at most 0.15; ties go to the leftmost. No such token: no pair. One lower
token gives at most one pair; an upper token may serve several.
Agree = both A or both B.

## Statistic

S = agreeing pairs / pairs, pooled over the three classes (sums of agreements over sums of pairs).
Excess = S_observed - mean of S over the null. Reported per class too (not deciding).

## Null

10,000 re-pairings, seed 1631. In each, every lower line that has a line above in its paragraph
gets, in place of that line, one eligible line drawn uniformly from the other eligible paragraph lines
of the same page (any paragraph; the lower line itself and its true upper line are excluded). Every
token keeps its rightwardness. S is recomputed over the pairs made with the replaced lines. p =
(1 + number of null S >= observed S) / 10,001. Lower lines with no candidate stay out of the
observed and the null alike (same set of lower lines in both).
Implementation: all (lower line, candidate line) results are tabulated once, packed into integers,
and the 10,000 draws pick candidates by `random.Random(seed)`.

## Positive control (run and kept before the manuscript is scored)

Run on the IT2a parse and twin list. Base copy: within each page, the contents of eligible lines are
permuted among the eligible line slots (lines kept whole), so page mix and in-line structure stay and
vertical dependence goes. 20 draws per arm; draw seeds come from `random.Random(1631)`.

* Unplanted arm: base copy as is, scored with the full rule (own 10,000-draw null per copy).
* Planted arm: base copy, then in line order top to bottom, per class in the order ch/sh, o/qo, t/k,
  each lower token that has a vertical partner takes the partner's form with probability .10 (its
  type is swapped for its twin of that class). Scored the same way.

Bar: planted passes (excess > 0, p < .01) in at least 18 of 20; unplanted passes in at most 1 of 20.
If either misses: verdict `control-failed`, the manuscript is not scored. Expected margin: the copy
adds about .10 x (1 - base agreement) ~ .04 to S; the null SD is about .5/sqrt(N pairs) / 2 with N the pair
count, so about 5 SD or more when N is above 1,500. The control run reports the actual margin.

## Decision (IT2a, pooled, one-sided)

* undecided: fewer than 300 vertical pairs.
* supported (the scribe copies the form above): excess > 0 and p < .01.
* refuted: p > .05, or excess <= 0.
* mixed: otherwise (excess > 0 and .01 <= p <= .05).
* control-failed overrides all when the bar above is missed.

ZL3b: same rule, labelled exploratory, and gets its own control run on its own parse.

## Not deciding

* Each class's S, excess, pair count, p.
* The same statistic with the line two above (same paragraph, offset 2), own null (seed 1631,
  candidates: eligible lines of the page except the lower line and its true line two above).

## Stops and caveats

* Page mix is kept by the null because candidates come from the same page; paragraph-level mix is not
  (candidates may come from other paragraphs).
* Choices the rule left open (the paragraph, line-above and tie handling, the mid-line restriction,
  gap reading, candidate exclusions, control base copy) are fixed here and not changed after results.
* Determinism: no set or dict order enters a result (sorted lists only); runs are checked with
  PYTHONHASHSEED 0 to 4.
* Nothing is committed by the task agent; the coordinator commits plan, twins and outputs.
  `stamp.txt` holds sha256 of plan.md and twins.csv taken before the control ran.

## Files

`scripts/t1631_run.py` (modes `twins`, `control`, `score`; one file; argument order: DL mode source OUT), outputs in `results/t1631/`.
