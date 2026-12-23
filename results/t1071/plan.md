# T1071 · Recount the T747 power check

[Issue 674](https://github.com/nmoinvaz/voynich-log/issues/674) ·
[Source plan](../t747/plan.md) · [Published gate](../t747/tables.md)

T747 and T740 had other runners. I wrote T735, T1053 and T1061 and
inspected T740's sources. I checked T747 and the named readers for
conventions absent from the plan. Use a fresh standard-library reader
and paired page resampler. Do not import any reviewed script.

| Reading | Section | Informative strata | Raised hits / 20 | Plain hits / 20 | Testable |
|---|---|---:|---:|---:|---|
| ZL3b | A | 27 | 2 | 0 | No |
| ZL3b | B | 39 | 4 | 0 | No |
| IT2a | A | 34 | 2 | 0 | No |
| IT2a | B | 48 | 5 | 0 | No |

Supported on exact agreement with every cell, refuted on any miss,
undecided if a check cannot run. The cutoff is 16 detections. Keep
T747 undecided. No observed odds, alternative strata or exploratory sweeps.

## Synthetic checks before any count

Commit the plan, parser and toy checks first. Exercise exact page and
word-count matching, even and tied medians, unreadable endings, the
one-glyph rule and independent page boundaries. Require exact hand-derived
Mantel–Haenszel odds on synthetic tables. Check that paired resampling
drops undefined draws. A mutation assigning median ties to short lines
must fail.

## Gate

Read paragraph loci in file order for each reading. Use ZL language tags
for both. Assign paragraph roles before excluding empty lines. Calculate
each page median over every nonempty paragraph line, including unreadable
endings and single-line paragraphs. Compare noninitial final lines at or
above the median with middle lines of the same page and word count.
Require a readable last word. The binary label is one glyph or ending in m.

Keep pages even if no stratum has both roles. Use lexicographic page
order and first eligible occurrence of each word count. Shuffle labels
within each two-role stratum starting with the final slots then the
middle slots. Restart Random(747) for each reading and section, consuming
20 raised copies followed by 20 plain copies. For pooled probability p,
the plant changes zeroes in final slots to ones with probability p/(2+p).
This gives odds 1.5 times the pooled odds. The unraised arm only shuffles.

Compute Mantel–Haenszel contributions after the exchange only. Pair
numerator and denominator on the same 2,000 whole-page draws sampled
with replacement using a separate Random(747). Exclude zero denominators.
Use linearly interpolated 2.5th and 97.5th percentiles. Count detections
when the lower end exceeds one. Show the plain upper endpoint below 1.5
diagnostically. Verify every CSV by byte comparison.
