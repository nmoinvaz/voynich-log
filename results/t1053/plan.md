# T1053 · Recount the T750 spacing controls

[Issue 656](https://github.com/nmoinvaz/voynich-log/issues/656) ·
[Original plan](../t750/plan.md) · [Original gate](../t750/tables.md)

T750 and its parent T746 were other runners' work. I authored earlier
helpers T727 and T735. Rebuild the reader and controls from scratch in
standard-library Python. Use the pooled GC conversion table as data.
Read the original sources for missing conventions and document omissions.

| Reading | Long final usable gaps | Marks | Detections at 1.3 / 20 | Minimum |
|---|---:|---:|---:|---:|
| ZL3b | 752 | 90 | 14 | 16 |
| GC2a | 1,216 | 133 | 14 | 16 |

Supported if all counts and the failed calls match, refuted on any miss,
undecided if a check cannot run. Unraised calls are descriptive. Keep
T750 undecided. Never calculate the observed ratio or sweep plant sizes.

## Gate before any file count

Commit this plan and the synthetic checks first. Require the four band
boundaries, exclusion of an unreadable comma chain and adjacent separators,
a drawing break, page medians including even sizes and ties, and exact
agreement of the expected count with enumeration of all placements.
A deliberate omission of a seeded mark must fail.

## Recount

Use ZL paragraph keys as the frame and derive paragraph positions within
each reading before dropping zero-gap lines. Count periods and commas
between readable groups and inside readable comma chains, never across
a drawing break. The median uses all split words on retained lines, even
unreadable words. Single-line paragraphs are separate. Long final means
a final but noninitial line with at least the page median number of words.

Within each page and usable-gap band, exchange a fixed number of marks
among all slots. Bands are 1–4, 5–7, 8–10 and 11+. Restart Random(750)
for each reading. Run 20 raised copies then 20 plain copies. Use the
original sampling order. With mark rate r, raise each unmarked long-final
slot independently with probability min(1, .3 r / (1 − r)). A full
stratum has nothing to raise. Recompute expected long-final marks with
the changed total. Only synthetic copies enter any interval. Reuse 2,000
whole-page samples with replacement from Random(750) for each copy.
Call the copy if the interpolated lower 2.5th percentile exceeds one.
Replay all CSVs by byte comparison.
