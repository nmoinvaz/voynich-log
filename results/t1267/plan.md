# T1267 · Recount of T658: plan, written before any count

## Read before writing this

T658's README.md, plan.md, amendment.md, tables.md and controls.md, issue #870, and F740.
A text search of findings.csv for related ids also printed other rows, among them F685 (T586),
F715, F718, F727, F729 and F1287 (T1207, a replay of T658). F1287 names rounding slips in F740
and T658's README, so those are not blind finds here. No T658, T586 or loader script and no
other output was opened.

## What is counted

In ZL3b, GC2a and IT2a (~/Source/voynich-log/dl/ivtff): the opening class of every paragraph
line, directed pairs with the line above inside a paragraph, exact means, exact distributions,
two-sided p, BH at .05, displacement, T644's orientation-upper p, and the controls.

## Steps (first pass, natural readings)

1. Lines: loci whose type starts with P. A paragraph opens at <%> and closes at <$>.
2. Drop <...> tags and {} braces, take the first choice of [a:b], take the first word.
3. Class: cth t, ckh k, cph p, cfh f, ch, sh, then q o d y s t k p f, else other. An unreadable
   or missing first glyph is other.
4. GC2a is in v101: map each first v101 glyph to the majority class that ZL3b gives the same
   locus, over loci where ZL3b and IT2a agree.
5. Fixed slots are lines 1, 2 and last; the rest of each paragraph is exchangeable.
6. Testable: ordered pairs of different classes with ZL exact mean >= 5. Same list everywhere.
7. Per pair, exact count distribution by dynamic programming, convolved over paragraphs.
   p = min(1, 2 min(P(X>=obs), P(X<=obs))). BH step-up over all testable pairs.
8. Displaced: a passing deficit sharing upper or lower class with a passing excess of strictly
   smaller raw p. Replication: passes, not displaced, same direction, in ZL and GC.
9. Orientation-upper: P(forward >= obs) given each paragraph's observed number of adjacencies
   of the two classes in either order.
10. Controls on ZL with Random(658) streams of this recount: 200 planted-triple trials
    (targets round(mean)+26, up to 100 attempts, swaps of middle lines), 200 unplanted
    shuffles, and 200 single-pair draws per feasible pair at round(1.70 mean), halves up.

## Tolerances

* Exact values (classes, pair list, observed counts, means, p, BH-p, ratios, maxima, targets,
  feasibility, pass and displaced flags): equal at the precision T658 prints.
* Draw-based values: T658 used 20 draws. For each aggregate, take 2,000 resamples of 20 from
  this recount's 200 draws. SE is their SD times sqrt(1 + 20/200). The value matches if within
  3 SE of this recount's mean on the 20-draw scale. For a proportion the SD is at least the
  binomial one at (k+1)/(n+2), so that all-success draws do not give SE zero.
* Count of pairs detected 16/20 or more: mean and SD of the sum over pairs of
  Bernoulli P(Bin(20, q) >= 16), q = (k+1)/(200+2); match within 3 SD.
* Per-trial rows of the joint control (which triple, which counts) depend on T658's random
  stream and are not compared. In the audit table, mean and raw p are compared as functions of
  the printed count.

## Which rows decide

Deciding: the testable set, observed counts, exact means, the other exact table values, pass
and displaced flags, the excess set in each reading, the seven replications, ten before the
filter and the three deficits, and the draw-based values that feed T658's gates (triple
recovery, clean shuffles, additional calls before and after displacement, pairs at 16/20).

Not deciding, reported: rounded figures in prose (F740, README) and other draw-based values
(single-pair rates per pair, displaced 24/28, 25 shared shortages). A prose rounding that does
not follow from the exact value is a text slip, since the issue's exact list is testable pairs,
observed counts, exact means and the excess set.

## Decision (from the issue)

supported if the deciding values match; refuted if one fails under the reviewed code's
convention, with a concrete case; undecided if a check cannot run.
