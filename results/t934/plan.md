# T934 · Do paragraph starts favor alternate P lines?

[Issue 537](https://github.com/nmoinvaz/voynich-log/issues/537), c1d9a62c.
Apply T784.load unchanged to ZL3b-n then IT2a-n. Its folio pattern excludes
fRos. Keep H 1–5, L A or B, at least four paragraphs, all quires. Include
quire 20 ($Q=T) in the decision. Show that quire and its complement separately
as descriptive results. Only lines counted in T784's paragraphs enter the
line number. The first such line is line one.

On a page of n paragraphs, count starts 3 through n−1 inclusive following an
even total of these lines. X is the sum over pages. Hold the first and last
paragraph lengths fixed. The first, second and last starts cannot move under
the null. Permute interior lengths independently within pages. Every ordering
of their parities is equally likely. Count these by dynamic programming and
convolve page distributions. Use the inclusive upper tail. Supported if both
readings reach p ≤ .05, refuted at the gated size if neither does, undecided
if only one does. This compares positions in the transcriptions. It cannot
establish physical ruling.

## Gate before counting real starts

Freeze the SHA256 of the UTF-8 repr of sorted tuples of page, first length
modulo two, number of interior lengths and count of odd interior lengths.
Compare these with the margins-only pilot.

| Reading | Pages | Variable | Starts | Cut | SHA256 |
|---|---:|---:|---:|---:|---|
| ZL3b | 48 | 40 | 264 | 148 | 536b0e91f79e96cb86c7c993352697ef0d01ac43d05ba604d0c4aef0a115070b |
| IT2a | 56 | 43 | 281 | 158 | 7148c434b28469a1d4f800fa9afedfbc9cad6e3a7b11c44ea42fea9f174c6b0d |

Exhaust toy permutations including ties, all-even interiors and both initial
phases. Reject an indexing mutation that counts the last start. Check each
page law separately by distributing even lengths between the odd lengths.
Choose the smallest X with inclusive upper tail at most .05. Tilt null weights
by (3/2)^X, requiring exact power ≥ .80. Use Random(934) once, ZL then IT,
null then plant. Draw 200 per arm from integer weights in ascending X order,
multiplying planted weights by 2^max(X) to clear denominators. Require ≤16
null calls and ≥160 planted calls per reading. Any gate miss means
control-failed. Commit the gate before counting actual positions.
