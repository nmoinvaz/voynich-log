# T886 · Do starts recorded in one reading cluster at the page foot?

Issue #489. T794 measured boundary alignment. T885 found fewer short last paragraphs
than expected. This audit tests one paired contrast. It treats neither reader as ground truth.

Use T784.load and eligible by reading. Reconstruct every admitted P locus in order with
its page and line number, <%> start and <$> end. Require identical ordered P keys on
pages eligible in both readings. Omit the first P line from the boundary candidates only.
Take the union of remaining explicit starts and require at least two. For each page hold
fixed n union starts and k seen in only one reading. Exchange paired states within page.
X counts pages where the last union start appears in only one reading. Sum independent
Bernoulli variables with probabilities k/n. Inclusive upper p <= .05 supports foot
concentration, otherwise refuted at fourfold odds. No separate test by reading.

## Gate

First reproduce T885's full-sample counts and every T784 length. Hash the UTF-8 repr of
sorted (page, 1, n-1, k) tuples. Require e7c67c31e7b752b05b99017780b9b996a27b6f533154faa6fba01f60fa9b5760.
The pilot used margins only. The threefold plant fell below the required power.
Exhaust a toy distribution. Test dropped lines after an explicit end versus a real merge.
Force one spurious start and separately swap the end chosen. Both mutations must fail.

| Arm | Exact probability | Calls in 200 |
|---|---:|---:|
| Uniform | ≤.05 | ≤16 |
| Fourfold odds | ≥.80 | ≥160 |

Sample integer weights with Random(886), null then plant weighted by 4^X. Stop as untestable
on failure. Commit the controls before measuring the last union start on any real page.

## Descriptive accounting

Show losses at each restriction. At each discrepant final boundary, replay the missing side
up to that line. An open paragraph means a merge, otherwise the reader drops lines until
the next start or page end. Insert just the absent final start, preserving every end and
all other lines. Report T885 short-last counts before and after on these same paired pages,
including a signed ZL minus IT gap. No causal interpretation or second verdict.
