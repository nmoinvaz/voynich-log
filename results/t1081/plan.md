# T1081 · Independent recount of the B aiin gate

[Issue 684](https://github.com/nmoinvaz/voynich-log/issues/684) tests
only the B aiin rows of [T733's gate](../t733/gate.md).
T733 stays undecided. Do not measure actual opening endings, section A
or other targets. Use Python's standard library, the three normalized
transcriptions under DATA/ivtff and the published T442 GC table.
The base is origin/main at aa1c9250. The solver revision is 73d38a1c
for provenance only. No solver is used.

| Reading | Kept | Expected | Added | Complete | Found | Mean | Noisy |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 610 | 60.72 | 31 | 18 | 18 | 1.515 | 0 |
| IT2a | 618 | 58.00 | 28 | 19 | 19 | 1.475 | 0 |
| GC2a | 575 | 52.94 | 26 | 19 | 19 | 1.504 | 1 |

Require exact counts, expectation within .005, mean within .0005 and
at least 16 detections in 20 trials per reading. Supported on all
matches, refuted on any miss, undecided if a check cannot run.

## Scope and independence

Other runners produced T733 and T725. I wrote upstream T715 and T632.
My earlier inventories T763, T793, T794, T807, T809 and T883 covered
this area, including T794's paragraph screen. I read the published
results and gate. After filing I checked the original conventions for
parsing, ordering and draw consumption. No original code is imported.
Count unstated parsing steps as plan defects and list them in the report.

## Method

Use B paragraph lines with the T715 First selection. Require readable
outer slots after trimming a split opener, a readable unsplit next
opener in the paragraph and at least four readable words. Count opener
glyphs before dropping lines without a mate. Require at least 30
openers of that glyph. Keep only lines with at least two words of that
glyph. Remove the first glyph and sort the closing units before any
redraw. Expose only target positions in this sorted inventory.

For each glyph sum the target fractions E and add floor(E/2 + .5).
Restart Random(733) per reading, choosing a uniform slot on each line.
Visit glyphs alphabetically and sample lines without replacement.
Draw a target slot on each chosen line. Stop that trial at the first
shortage. Average ratios over completed plants only. Count noisy
detections on every unplanted trial.

Use a separate Random(733) for 2,000 whole-page draws in first-seen
order, reused across trials. Compute the ratio of sums for each draw.
Detection requires the linearly interpolated lower 2.5th percentile
strictly above one. Report the upper 97.5th percentile as well.

## Gate before counts

Commit toys for the eligibility cutoff, allocation with half ties,
a known positive plant, impossible exchanges, page weights and
an opposite mutation that admits a different first glyph. Require
all toys to pass and the mutation to fail before opening the files.
Regenerate and compare all CSVs byte for byte.
