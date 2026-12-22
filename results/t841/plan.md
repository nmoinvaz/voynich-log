# T841 · Are adjacent interior lines similar in total glyph count?

[Issue 444](https://github.com/nmoinvaz/voynich-log/issues/444), fixed at 21736271.
Build on T136, T338, T434b (F495) and T794.

Use ZL3b-n and IT2a-n separately with T832's A/B page map from ZL and
T832 full-line glyph counts ignoring spaces. Use each reading's own T794
explicit paragraphs in native P order. Break on page change, an explicit
start or the previous explicit end. Drop the first and last line of each
paragraph. Keep paragraphs with at least four remaining lines, all nonempty.
Never bridge a break or an empty interior. Preserve ties.

Pool absolute differences in total glyph counts across adjacent interior
pairs. S is their mean. In a uniform random ordering each edge has the mean
absolute difference over unordered pairs in its paragraph. Weight that
exact expectation by edge counts. Report 100 times (1 − S / expectation).
Independently shuffle all interior lengths within each paragraph. Use
integer sums, lower tail including ties, adding one to numerator and
denominator. The pooled row decides. A and B are descriptive and use the
same draws. Both readings significant supports, neither refutes at the
gated strength, one is undecided. A pattern could reflect available space
around illustrations or writing habits.

| Setting | Value |
|---|---:|
| P cutoff | .05 |
| Final shuffles | 9,999 |
| Shuffles per control | 999 |
| Trials per arm per reading | 100 |
| Minimum planted calls | 80 |
| Maximum negative calls | 10 |

## Before observed order

Use only sorted interior totals within each paragraph. Assign the sorted
values to ranks of normal scores, restarting independently for each paragraph.
First score is standard normal. Each next score is rho times the previous
plus an independent standard normal times sqrt(1 − rho squared). Use rho
0 for negatives and .35 for plants. Each trial has independent exchanges
of the sorted totals. Seed NumPy PCG64 via SeedSequence with 841, reading
index (ZL 0, IT 1), arm (negative 0, plant 1, final 2), trial (1–100 or
0 for final) and purpose (scores 0, exchanges 1).

Exhaust a tied toy against the exact mean. Verify reversal invariance,
paragraph and page boundaries, rejection of empty interiors and a deliberate
failure. Commit both readings' gates before scoring. Stop as untestable if
either reading misses a control bar. Require byte-identical replay.
