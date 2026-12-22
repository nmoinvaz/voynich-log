# T899 · Unreadable label marks on shared slots

[Issue 502](https://github.com/nmoinvaz/voynich-log/issues/502). Exploratory because
T898's full-sample comparison is known. Base 39d5d1af predates the T898 merge.
Use the same T442 parser with the fRos extension. Check the T898 word inventory
before scoring. Accept first alternatives, commas and both drawing marks as in T898.

Pair L and P loci by page and numeric ID. Require one locus per file among those
families, the same family and equal positive native word counts. Pair by index,
including singletons, and retain slots where both words match [a-z?]+. Do not require
equal glyphs. Each file supplies its own page and exact atomic length strata with
each ? counted as one glyph. A target is a label word. A flag means at least one ?.
Report coverage losses and both, one or neither reader marking the slot. A shared
index cannot guarantee shared ink. Neither comparison explains a reader's choice.

### Controls and analysis

Freeze margins only before scoring. A stratum contributes to the test when both groups
occur and flags vary. Else the target flag count is fixed. Show full and informative
coverage separately. Sum flagged targets in informative strata. Given a targets, b controls
and d flags, weight x flagged targets by choose(a,x) times choose(b,d−x). Convolve across
strata with T862. Use the inclusive upper tail at p ≤ .05. Report the Mantel–Haenszel
odds ratio as a companion measure. Exchangeability within each stratum is an assumption.

Require exhaustive agreement on a toy and a failing mutation. Match the margin hashes
from the power pilot. Use a single Random(899) stream, ZL then IT, odds 1 then 6 within
each frame. Sample 200 counts per arm directly from the conditional distribution tilted
by odds raised to the count. Exact null rejection must be ≤ .05 with ≤ 16 simulated calls.
Exact power at 6× must be ≥ .80 with ≥ 160 calls. Both frames must pass. On failure
report control-failed and stop. Commit passing controls before observed scores. Verify
saved tables byte for byte.

Check unequal counts, duplicate keys, invalid pieces, compounds, a forced label
mark reversed into a running word, and the wrong-index mutation. Both readings
significant gives supported, one gives undecided, neither gives refuted at sixfold
odds only. Power at fourfold odds was insufficient. A negative call cannot rule
out effects of the size seen in T898.
