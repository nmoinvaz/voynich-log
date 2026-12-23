# T1274 plan: independent recount of T495

Written before any count. Read so far: issue 877, results/t495/plan.md, results.md, controls.md,
finding F584, and the raw lines of f1r, f70v2 and f70v1 to see the file format.

## Data
~/Source/voynich-log/dl/ivtff: ZL3b-n.txt and IT2a-n.txt. Python standard library, one process.

## Steps
1. Zodiac pages are those whose ZL3b page header has $I=Z. Count them, and those with label loci.
2. A label locus has locus type Lz. A group is a run of consecutive label loci. A new group starts
   at a label locus marked `@`, or at one whose preceding locus on the page is not a label locus.
3. Clock angle from `<!HH:MM>` right after the locus header: (HH mod 12) x 30 + MM x 0.5.
4. Reference = clock angle of the first label of the page's first group.
5. Tested ring = a group of exactly 10 labels, all clocked, that is not the page's first group.
   Offset d = (angle of its first label - reference) mod 360. Hit if the circular distance from d
   to the nearest of 0, 120, 240 is <= TOL. TOL 12 primary; 7.5 and 36 sensitivities.
6. Null: each ring's ten labels in turn are the start; q = fraction of the ten that hit.
7. Cluster = pages with the same tuple of group sizes, kept if it has a tested ring. A cluster hits
   when more than half of its tested rings hit. p = P(H' >= H), exact Poisson-binomial over
   clusters. Per-ring p: the same over rings.
8. Merged sensitivity: drop groups of one label from the tuple, then treat 19+10 as 20+10 and
   5+16+10 as 4+16+10.
9. IT2a: groups from the IT2a file by the same parser, clocks from ZL3b by locus ID.
10. Exploratory counts: start clock of every group of 4 or more labels, the smallest arc holding all
    of them, and the rings within 12 and 7.5 degrees of 120 or 240.
11. Controls: 200 synthetic ZL-format files per row and per TOL, written to disk and parsed again.
    Real pages' group sizes. Labels evenly spaced inside a group. Reference and untested ring starts
    uniform on the clock, rounded to a minute. Unplanted: one uniform offset per cluster, copied to
    its pages with uniform jitter in [-7.5, 7.5]. Planted: each cluster's offset is 0, 120 or 240
    with the same jitter. Half: each cluster is planted with probability 0.5. Fixed seed.
12. Decision rule from T495: favored if p < .05 in both; refuted if p > .2 in both; control-failed
    if planted < .90 or unplanted > .05 at TOL 12; untestable below 3 clusters; else undecided.

## Tolerances
* Counts, sizes, offsets, clocks, flags and exactly enumerated probabilities: exact, after rounding
  mine to the digits T495 prints.
* Control rates (drawn): |T495 - mine| <= 3 x sqrt(r(1-r)/200), r = my rate. A rate of 0 or 1
  therefore needs an exact match.
* The expected span of a uniform draw ("about 347"): within 3 standard errors of the mean from
  100000 draws of 28 points, plus 0.5 for the rounding of the printed value.

## Deciding rows
Every number in F584 and in the hypothesis of issue 877: page, ring, cluster and hit counts, the
primary cluster and per-ring p values in ZL3b and IT2a, the planted, half and unplanted cluster-test
rates at TOL 12, the 28 starts with their earliest and latest clock and arc, the count of rings a
third of the way round, and the verdict word. All other numbers in T495's report are compared and
reported, but do not decide.

## Verdict
supported if every deciding row passes; refuted if one fails under this reading, or under the
reviewed code's convention where T495's plan leaves a step unstated; undecided if a check cannot run.
