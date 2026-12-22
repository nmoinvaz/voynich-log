# T853 · Internal gallows at shared offsets

[Issue 456](https://github.com/nmoinvaz/voynich-log/issues/456) at f4c36afc.
For ZL3b and IT2a separately use T794 explicit native P paragraphs and
the common ZL A/B page map. Keep only consecutive P lines within one
paragraph. Never bridge an exclusion. Each line must have only readable
lowercase a–z tokens and neither literal drawing marker. Use T442 tokens,
T632 EVA glyphs and T348 offsets with a single space. Use every word for
the offset. On both lines exclude first and last words and the first
and last glyph of every word. Match only exact offsets measured from zero.
The eight gallows are k, t, p, f, ckh, cth, cph and cfh.

Group eligible slots by page, lower horizontal fifth (floor of five times
offset divided by the lower glyph-plus-space width) and parity of the lower
line's zero-based ordinal among all P lines on that page before exclusions.
Use native order rather than numeric locus gaps. Verify no line can appear
as both upper and lower within a stratum. The alignment is an approximation
in transcription units, without image coordinates.

For each stratum of n slots, u upper and l lower gallows, the exact expected
count is u times l divided by n. Sum across strata. Report observed over
expected, with A and B beside. Exchange lower flags within strata, upper
flags fixed. Independent hypergeometric draws implement this permutation
exactly. Use an inclusive upper tail and add one to both counts.
Pooled p ≤ .05 in both readings supports, neither refutes at the gated
strength, one is undecided.

## Before any observed co-occurrence count

Freeze slot identifiers and separate upper and lower margins. Exhaust
overlapping flag choices on a toy, check offsets including a one-space
mutation and compound glyphs, gaps, paragraph boundaries and self-matches.
Only margins may enter the controls. Negative lower flags are uniform.
The plant draws successively without replacement, giving positions under
upper gallows three times the weight. All stratum margins stay fixed.

| Setting | Value |
|---|---:|
| Trials per arm per reading | 100 |
| Null draws per trial | 999 |
| Minimum planted detections | 80 |
| Maximum negative calls | 10 |
| Observed null draws | 9,999 |

Use NumPy PCG64 with seeds [853, reading index in sorted order, arm,
trial, purpose]. Arms 0 negative, 1 plant, 2 observed. Trials start at
one with zero for observed. Purposes 0 assignment and 1 exchange.
Stop as untestable if either reading misses a bar. Commit the gate
and slots before scoring. Require byte-identical replay.
