# T1066 · Recount of the T738 drawing-gap control failures

[Issue 669](https://github.com/nmoinvaz/voynich-log/issues/669) ·
[Original plan](../t738/plan.md) · [Published controls](../t738/gate.md)

T738 and T721 were run by others. I wrote T667, T693 and T793. This
recount uses a fresh standard-library parser and resampler. No original
imports. Record the execution conventions the reviewed plan delegates.

| Reading | Side | Targets | Continuing-line D | Detections |
|---|---|---:|---:|---:|
| ZL3b A | First | 197 | +.18145 | 5 |
| ZL3b A | Last | 407 | +.01119 | 0 |
| ZL3b B | First | 160 | +.14769 | 2 |
| ZL3b B | Last | 176 | −.24497 | 7 |
| IT2a A | First | 210 | +.18456 | 2 |
| IT2a A | Last | 429 | −.04118 | 2 |
| IT2a B | First | 162 | +.15818 | 5 |
| IT2a B | Last | 171 | −.35196 | 12 |

Supported if counts match exactly, traits are within .0005 and every
cell falls below 16 detections in 20 copies. Refuted on any miss.
Undecided if blocked. T738 stays undecided. Compute no observed gap D
and no secondary arms.

## Checks and rule

Commit synthetic tests first. Require both edges of a segment between
drawings, unreadable edge rejection, the exact three-word cutoff and
both planted signs. Reject a mutation dropping the middle segment.

Use each reading's own paragraph records. Rebuild the continuing-line
scale as the population SD across retained readable word lengths, using
T667's split filter. Compute first and last word contrasts against all
other readable words on the line, in units of that SD.

Independently parse drawing breaks under T738's rules. Collect only
sorted readable lengths from qualifying segments. Use a fresh Random(738)
per reading, section and target to shuffle each segment in file order
over 20 copies. The target is always the first shuffled length.
Add half the continuing-line D in standardized units. Resample pages
in first appearance order with replacement, 2,000 draws from a separate
Random(738). Use percentile endpoints. Detect only if the interval excludes
zero on the trait's side. Compare the unplanted copies descriptively.
