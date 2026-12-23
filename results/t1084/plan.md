# T1084 · Recount T761's nearest-bin control

[Issue 687](https://github.com/nmoinvaz/voynich-log/issues/687)
covers only the primary power gate in [T761](../t761/t761.md).
Do not score the actual trend, graded plant or other arms. T761
stays undecided. Base b9f331db, solver revision 73d38a1c for
provenance only. No solver is used.

| Reading | Pairs | Pages | Sizes in bin order | E in bin order | Cut | Complete | Detected | False |
|---|---:|---:|---|---|---:|---:|---:|---:|
| ZL3b | 3311 | 196 | 1321 / 917 / 461 / 204 / 408 | 90.5 / 56.0 / 22.4 / 8.7 / 34.2 | −.80 | 20 | 6 | 2 |
| IT2a | 3277 | 196 | 1378 / 922 / 420 / 161 / 396 | 93.1 / 54.7 / 18.5 / 7.2 / 30.9 | −.80 | 20 | 2 | 0 |

Require exact counts, E within .05, cut within .005 and both below
16 detections in 20 trials. Supported if all checks match, refuted
on any miss, undecided if a check cannot run.

## Independence

I wrote upstream T658. Another runner wrote T761 and parent T759.
My inventories T793, T794, T807, T809 and T883 covered this area.
T794 screened last-word locators and included the ZL pair count.
T807 screened bracket changes. I saw the published plan and report.
After filing I consulted the delegated parsing, exchange, random
stream and planting conventions. List unstated parse steps as plan
defects in the report. Use only fresh code with the Python standard
library and the two normalized inputs under DATA/ivtff.

## Controls before counts

Commit toys for adjacent retained lines, paragraph and page breaks,
compound glyphs across all distance boundaries, an exhaustive small
exchange, average ranks with ties and feasible and impossible plants.
A mutation counting compound glyphs by letter must fail.

## Recount

Use T328's retained P lines on A/B pages. Within a page, exclude
a pair if the upper line ends or lower line starts a paragraph.
Use the first glyph of each last readable word and absolute differences
of summed readable glyph lengths. Bin starts are 0, 3, 6, 10 and 15.
Use T658's seven directed pairs. Compute each expected count from
the two margins within page and bin.

Restart Random(761) per reading. Shuffle lower classes within sorted
bin and page groups for 10,000 samples. Require each bin mean within
four Monte Carlo standard errors of its exact expectation. Use
Spearman's correlation of bin order and count divided by expectation,
averaging ties. Include equality within 1e-12 and the extra observation
in the lower tail. Report the largest simulated rho with p below .05.

Draw all 20 fresh exchanges before planting. For each draw sample
the nearest-bin goal by summing independent Bernoulli draws with
probability 1.37 E / n. Increase the count by uniformly sampling
eligible within-page swaps without overshoot until at least the goal
or no swap remains. Verify preservation of margins. Detect only on
completion with p below .05. Count unplanted calls on the same draws.
Compare all CSVs byte for byte on replay.
