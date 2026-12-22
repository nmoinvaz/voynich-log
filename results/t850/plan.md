# T850 · Does line fill similarity reach two lines away?

[Issue 453](https://github.com/nmoinvaz/voynich-log/issues/453) at 14b5ce4f.
Use T849's clear paragraphs in IT2a and ZL3b separately. Reuse T841's
ordered P lines, T846's frozen paragraph membership and T849's sorted
interior multisets. No new clearance decisions.

Retain interior positions 1, 3, 5 and so on in reading order, beginning
with the second line of the paragraph. Require at least four retained
positions. Never join paragraphs. For the descriptive opposite parity
begin at interior position 2 and apply the same minimum independently.
Freeze indices, samples and controls before using ordered manuscript totals.

S is the mean absolute difference over consecutive retained pairs, pooled
by reading. E is the exact expectation under independent permutations of
each paragraph's retained lengths, weighting paragraphs by their retained
pair counts. R = 1 − S/E. Use integer sums, counting ties in the lower tail
and adding one to both numerator and denominator. Call only if both
thresholds hold. Both primary calls support, neither refutes at the gated
strength, one is undecided. A zero expectation cannot support a call.

| Setting | Value |
|---|---:|
| Minimum reduction | .10 |
| Maximum p | .05 |
| Final permutations | 9,999 |
| Trials per control per reading | 100 |
| Permutations per trial | 999 |
| Minimum slow plant calls | 80 |
| Maximum calls per negative | 10 |

## Gate

Only sorted full interior totals may enter. Rank them by synthetic scores
independently within each paragraph, then thin and test against each
trial's own thinned null. Use independent standard normal innovations.

| Arm | Scores for positions i from zero |
|---|---|
| 0 | Independent e_i |
| 1 | e_i + e_(i−1), fresh initial innovation at each paragraph |
| 2 | e_i + 3 × sign × i/(n−1), independent fair sign per paragraph |

Use NumPy PCG64 seeded with [850, reading index in sorted order, arm,
trial, purpose]. Trials start at one, purpose zero generates scores and
one permutations. Use arm 3 for the real samples, trial zero for the
primary and one for the descriptive parity. Verify no adjacent lines,
exhaust a tied toy, check reversal and a deliberate off-by-one error.
Stop as untestable if any gate fails. Require byte-identical replay.

After thinning, a stationary one-dependent process has exchangeable
retained observations. Slow variation and a recursive writing habit can
both persist at this distance. This comparison cannot identify a cause.
