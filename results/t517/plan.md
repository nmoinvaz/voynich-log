# T517 plan: do all the wheel rings start at the upper left?

Written before any scoring. Data: `dl/ivtff/ZL3b-n.txt` only.

## Hypothesis

A 15th-century scribe who drew a ring of labels began it at one habitual pen position (upper left, about 9 to 10 o'clock) on every wheel, zodiac or not. The start position is a habit of the hand and page, not a calendar point.

## Count (done before scoring, by `grep` of the transcription)

Clocks `<!HH:MM>` occur only on the 12 zodiac pages and on four cosmological pages (f69r, f69v, f70r1, f70r2) plus a few single loci elsewhere. Outside the zodiac the labels of a ring are `Ro` or `Ri` loci (ZL ring text), not `L` loci. A ring is a maximal run of consecutive loci of one type with a clock on every locus and 4 or more members.

Rings outside the zodiac that meet this: f69r (22, `Ro`), f69v (28, `Ri`), f70r1 (9 and 6, `Ri`). That is 4 rings on 3 pages, hence 3 layout clusters (each page has a layout of its own). The other ringed pages (f57v, f67r1, f68r1 to f68v3, f85r2) have no clocks on their rings and are untestable. The script lists them.

## Rule (fixed from the task, details fixed here)

- Start of a ring = its first locus in ZL numbering order. Start angle = clock angle (30 degrees per hour, 0.5 degree per minute).
- Unit = page layout cluster. Zodiac clusters are the T495 clusters (same group-size signature). Each non-zodiac page is its own cluster.
- Statistic R = length of the mean of the cluster vectors, where a cluster vector is the mean unit vector of the starts of its rings.
- Null: each ring draws its start from its own label angles. For a cluster with several pages of one layout, one draw per group position is shared by all its pages (copied layouts are not independent). Exact enumeration when at most 2e6 combinations, else 200000 Monte Carlo draws. p = (1 + number of null draws with R >= observed) / (N + 1), with ties counted as hits.
- Held-out set: all non-zodiac rings. Zodiac pages are the discovery set (the arc was seen after scoring in T495) and are reported but not used for the verdict.
- Pre-specified secondary on the held-out set: V = mean cosine to the zodiac origin (circular mean of the zodiac cluster vectors, fixed before looking at the held-out starts). This asks whether the origin is the same one, not just a common one.

## Controls (run first, kept even if failed)

Synthetic ZL-format files with the real ring layouts and the real label angles of the held-out rings (and, separately, of the zodiac rings), read back through the same parser.

- Planted: one origin per file, drawn uniformly. Each ring starts at the label nearest to origin + U(-15, +15) degrees.
- Unplanted: each ring starts at a label drawn uniformly from its own labels, with the ring's circular order kept.
- 400 files per row. Pass if planted p < .05 in >= 90% and unplanted <= 5%.

If the held-out control fails, the verdict is control-failed and the held-out starts are not scored. If the held-out set cannot reach 90% power, the verdict is untestable.

## Verdict

| Held-out result | Verdict |
|---|---|
| controls pass, p < .01 | favored |
| controls pass, p > .2 | refuted |
| controls pass, .01 <= p <= .2 | undecided |
| fewer than 3 clusters, or planted power < .90 | untestable |
| unplanted false alarms > .05 | control-failed |

## Strongest alternative and what the data cannot do

Strongest alternative: the transcriber's numbering convention. The ZL transcriber numbers ring labels in an order he picked, plausibly beginning at the upper left because that is where a reader starts. ZL3b alone cannot separate the scribe's pen habit from that convention, so a favored result supports "the recorded start of each ring is at the upper left", not who chose it. A second alternative is a shared layout template copied from one exemplar page. With 3 clusters a single copied exemplar counts as 3, not 1. Both are noted in the report. The test cannot refute either.

## Exploratory (labeled as such in the results)

Whether clock order within each ring is monotone clockwise from the start; pooled zodiac plus held-out test; start angles per ring.

## Addendum A (written after the first control run, before any held-out scoring)

The first run (`results.md`, `controls.md`, `run.log`) returned control-failed under the rule as written: on the held-out layout the unplanted false-alarm share was .062 (independent draws) and .050 (copied draws) over 400 files each, limit .05. Planted power was 1.000. The held-out layout has only single-page clusters, so both unplanted rows draw from the same distribution; a share of 25 of 400 is within sampling noise of .05 (binomial standard error .011).

Follow-up, labeled a deviation: `scripts/t517b_rerun.py` computes the false-alarm rate of the held-out test exactly, as the share of null combinations whose own p is below .05 (no sampling). Pass if it is <= .05 and planted power (400 files, new seed) is >= .90. Only then does it score the held-out rings, into `results_rerun.md`. The verdict of record for the original rule stays control-failed; the rerun verdict is reported beside it and the coordinator decides which to use.
