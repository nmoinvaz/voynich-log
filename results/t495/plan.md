# T495 plan: where the ten-label rings sit on the zodiac wheels

Written before any offset was computed. Only the parser's page, group and clock counts were looked at.

## Hypothesis
If the ten-label rings mark decans, they start at fixed arcs of the wheel (a decan boundary), not at random clock positions.
Mechanism (15th-century scribe): the scribe laid out a 30-label sign wheel by thirds, so the label that opens a
ten-label ring sits 0, 120 or 240 degrees round from the sign's first label. The alternative (strongest): the scribe
started each ring wherever the pen or the drawing left room, so the start is arbitrary.

## Units, fixed now
* Pages: ZL3b header `$I=Z` (12 pages). Label locus: type `Lz`. Group: T482's rule (a run of label loci opened by `@`, or
  by an L locus whose predecessor is not an L locus; a text locus ends a run).
* Clock angle of a label: `<!HH:MM>` right after the locus header; angle = (HH mod 12) x 30 + MM x .5 degrees.
* Reference: the first label of the page's first group (the sign's first label). Needs a clock.
* Tested ring: a group of exactly 10 labels, all with a clock, that is not the page's first group (a first group holds the
  reference, so its offset is 0 by construction; counted as untestable, listed).
* Ring start: the clock angle of the ring's first label. Offset d = (start - reference) mod 360.
* Hit: circular distance from d to the nearest of 0, 120, 240 degrees is <= TOL.
* TOL primary = 12 degrees: one label of a 30-label sign wheel (360/30), the unit in which a decan is 10 labels.
  Pre-declared sensitivities (reported, not used for the verdict): 7.5 (the clock grid) and 36 (one label of the ten-label
  ring itself; 60% of the circle is a hit, so weak).

## Null: rotations of each ring, exact
Keep the ring's ten label angles. Let any of the ten labels be the start (cyclic rotation j = 0..9). The hit probability
q_r is the fraction of rotations that hit. Rings are rotated independently; joint distribution by exact enumeration.

## Dependence between pages
Pages sharing a layout are copies, so their offsets are not independent draws. Unit = layout cluster, not page.
* Cluster = pages with the same tuple of group sizes (primary). Sensitivity: merge 19+10 with 20+10, and 4+16+10 with 5+16+10.
* A cluster is a hit when more than half of its tested rings hit (a tie is a miss). Its null probability comes from the exact
  enumeration of its rings' rotations (product over rings).
* Statistic H = number of clusters hit. p = P(H' >= H), exact Poisson-binomial over clusters.
* Also reported, not decisive: per-ring count with independent rotations (anti-conservative when pages are copies).
IT2a has no clock. Its grouping is used (same parser, IT2a text), its clocks are ZL3b's by locus ID. It replicates the
grouping only, not the clock measurement.

## Controls, run first, output kept even if failed
Synthetic ZL-format files with the real pages' group sizes, written to disk and read back through the same parser.
* Unplanted: one random offset per cluster, copied by the cluster's pages with +-7.5 degree jitter (correlated null);
  other rings start at random angles. Pass: p < .05 in at most 5% of 200 files, at TOL primary.
* Planted decan layout: each cluster's ten-ring starts at 0, 120 or 240 from the reference (random pick per cluster) with
  +-7.5 jitter. Pass: p < .05 in at least 90% of 200 files.
* Half effect: half the clusters planted. Reported as power.
* Correlated-null check of the per-ring count: its false positive rate on the unplanted files (shows why the unit is the cluster).
If a control fails, report that and do not score the manuscript.

## Decision rule
* favored: p < .05 in ZL3b and in IT2a.
* refuted: p > .2 in both.
* control-failed: a control fails; manuscript not scored.
* untestable: fewer than 3 clusters have a tested ring.
* undecided: anything else.
Anything computed after seeing scores is exploratory and labeled so.

## Deviation noted before the final run
The merge sensitivity was written as "19+10 with 20+10", but the parser reads f70v2 as 19+10+1 (a lone unclocked label closes
the page). The first run therefore merged nothing. The merge now ignores groups of one label; it stays a sensitivity.
A short exploratory section (start clock of every group; offsets 120/240 only) was added after seeing the four offsets.
