# T1303 · Independent recount of T659 (#906)

Push before any count. Base `2d88f1af121accdacbd3e98a64376497873472b1`.
The report sources are T659's plan, README and tables and findings.csv
F738. No reviewed code or logs until the blind output is committed.
Use Python 3.10 standard library only, one process at nice 10. Use the
cached IVTFF files and T637 conversion data. Record digests. No decoding.

## Blind pass

1. Start with ZL3b-n paragraph loci (type beginning P) on pages marked
   L=A or B. Keep panel IDs and numeric line numbers. Index IT2a-n and
   GC2a-n by that same key, regardless of token count. Keep missing
   readings in inventory only. Check key uniqueness. Retain ZL file
   order. Do not substitute another page, line or endpoint.
2. Reconstruct T442 boundaries. Choose the primary alternative, keep
   ligature contents, remove inline markup and split on dots, commas
   and drawing gaps. Preserve unreadable units and whole original tokens.
   Map GC units to EVA with the fixed table, flag unknowns, and keep
   only complete lowercase alphabetic words as readable. Initially
   segment longest first with ckh, cth, cph, cfh, ch and sh as compounds,
   remaining letters singly. Record uncertainty about unreported units.
3. Test unequal token counts, bad endpoints, compound endings and
   joins on fixtures. Check self-agreement of readable ZL endpoints.
   Plant with Random(659), sampling round(5% of positions) without
   replacement from pooled paired ZL lines, conditioning the different
   replacement on section line-final frequencies. Try last words only
   and all readable positions, 20 trials per arm. A single token can
   change both endpoints. Report control results before interpreting
   agreement. Do not tune blind conventions to match.
4. Measure unanimity among all three at the original last word when
   all three last words are readable. Count unanimous m, any m, and
   disagreement in whole EVA last words. On discrepancies intersect
   three sets containing the original final word and, when readable,
   its immediate predecessor concatenated with it. Also check strict
   two-token availability and equality. Never skip an unreadable token.
5. For the paired subset additionally require all three original first
   words readable. Count lines single in any edition. Last and first
   measure unanimity on the respective word's final unit. Compute
   100 times the difference of counts divided by paired lines. Report
   A, B and pooled separately. Use page totals of paired differences
   and denominators. For each group reset Random(653), sample as many
   pages as present with replacement by choice in encounter order,
   keep all lines per page and form the ratio on each of 2,000 draws.
   Linearly interpolate quantiles at (n−1)p for p=.025 and .975.
   Check the original classifications against plan.md lines 16–18.
6. Commit the blind outputs, even on disagreements. Only then read the
   reviewed implementation and its dependencies for conventions. Never
   run or import the reviewed scripts. Record each unstated step and
   quantify its effect with staged recalculations in unstated.csv.
   Keep blind outputs intact. Judge with the reviewed conventions.
   Recreate secondary T375 results and control details after the blind
   commit if the report alone lacks essential constants or algorithms.
   Compare two fresh runs byte for byte.

## Fixed checks and tolerances

- Deciding rows are every result in tables.md lines 17–19, 25–27
  and 33–35 (A, B, AB), including the six interval bounds, plus the
  corresponding printed statements in README.md and F738. The test
  addresses transcription agreement, coverage, intervals and joins.
  Treat the separate T375 model, planted controls, self checks and
  their prose as diagnostic. Include their numeric results in checks.csv
  and flag slips separately. Do not turn a replicated T659 undecided
  classification into a claim about manuscript meaning.
- Integer counts, flags and categories must agree exactly. Deterministic
  percentages, differences and other rounded values must agree at the
  last displayed decimal (round to nearest, ties to even). Normalize
  signs and trailing zeros. Check each printed precision independently.
  For fixed-seed diagnostic plants and shuffles require the same counts
  and agreement at printed precision. Do not grant a sampling allowance
  for deterministic rows.
- For each of A low, A high, B low, B high, AB low and AB high, estimate
  the Monte Carlo standard error of that endpoint by resampling its own
  2,000 bootstrap values with replacement 2,000 times, taking the same
  interpolated percentile each time. Use Random(130301), Random(130302)
  and Random(130303) for A, B and AB respectively, sharing a resample
  between tails. Use the sample standard deviation of those estimates.
  The tolerance in percentage points is exactly three times that error
  for the same bound, including its occurrences in prose. Compare the
  unrounded recount to the published bound. Record each numeric tolerance.
- Record one value per checks.csv row with name, T659, recount, tolerance,
  deciding, pass and file:line. Supported if every deciding row passes,
  refuted for any deciding discrepancy under the reviewed convention
  with a concrete case, undecided if a required check cannot run.
