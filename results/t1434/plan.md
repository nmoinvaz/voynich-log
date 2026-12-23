# T1434 · Repetition of first glyphs on consecutive lines

Base `adeeeeb091f19f1c4f587d296be074bb47369256`. Freeze before
counting. Use #1037, results/t142_143.md:16–30, results/t127_129_092.md:1–6,
tasks.csv:128,144 and findings.csv:142 only. T127 defines the measure
and provisional shuffle count. Its separate result is outside scope.
Commit the toy tests before manuscript scores and the blind results
before inspecting the original code or dependencies.

## Deciding values

Every printed T143 numeric cell below decides, including the all rows.
Check F141's repeated ratios at the same precision. Require exactly
the listed qualifying glyphs and compare unrounded ratios to the bar.

| Line | Group | Glyph | Observed | Expected | Ratio | Missing share |
|---|---|---|---:|---:|---:|---:|
| 20 | A | o | 5 | 44.3 | .11 | 35% |
| 21 | A | y | 22 | 34.7 | .63 | 11% |
| 22 | A | d | 18 | 33.3 | .54 | 14% |
| 23 | A | all | 70 | 177.4 | .39 | 100% |
| 24 | B | y | 40 | 60.5 | .66 | 14% |
| 25 | B | d | 35 | 59.1 | .59 | 16% |
| 26 | B | q | 16 | 59.0 | .27 | 29% |
| 27 | B | s | 52 | 56.5 | .92 | 3% |
| 28 | B | p | 8 | 35.5 | .23 | 18% |
| 29 | B | o | 19 | 35.3 | .54 | 11% |
| 30 | B | all | 193 | 343.2 | .56 | 100% |

| F141 and task rule | A | B |
|---|---|---|
| Expected at least 30 | o y d | y d q s p o |
| Ratio at most .8 among qualifiers | 3 of 3 | 5 of 6 |
| General (at least 3/4) | yes | yes |
| Concentrated (one share above 50%) | no | no |

Check that A's o has the largest share in A and across the two
separate sets of shares. Require the exploratory general call.
Evaluate concentration separately across all glyphs in each group.
Recount supported only if all deciding rows match and the call follows.
Refuted on a deciding failure under the reviewed reading with a
concrete case. Undecided if any required check cannot run.

## Blind procedure

Read DATA/ivtff/ZL3b-n.txt in file order. Use numeric folio and panel
headers marked $L=A or B. Keep nonempty P loci. Take first bracket
readings, treat drawing gaps and uncertain commas as boundaries,
strip tags, keep letters in braces, split on dots and reject words
outside lowercase a–z. Use the first surviving word. Read cth, ckh,
cph, cfh, ch and sh before individual letters. Keep panel suffixes.
Compare consecutive retained lines on the same page across paragraph
breaks. No wrap or cross-page pairs. Include overlapping matches.

For A and B separately, shuffle each page's starts from the original
order without replacement on each draw. Use seed 1434 and 200 draws
provisionally per group following T127. Count adjacent matches per
glyph and sum over all glyphs for the total on each draw. Check the
mean independently against the sum of k(k−1)/n over pages with k
occurrences of the glyph among n starts. Divide observed by the
unrounded shuffle mean. Provisionally define missing pairs as the
positive part of expected minus observed, normalized by the sum
over all glyphs including those below the reporting cutoff. Audit
the net deficit too. Apply the cutoff only for the printed rows and
general rule. Compare the committed loader with brace deletion after
the blind commit. Judge using the logged convention if required.
Recover the original draw count, seed, shuffle, units, denominator
and thresholds after the blind commit. Record unstated steps and effects.

## Tolerances

* Exact counts, glyph sets, tallies, rankings and calls. Deterministic
  values must match the last printed digit. Half units are .05 pair
  for expected, .005 for ratios and .5 percentage point for shares.
* For draw-based quantities add 4 hypot(SE_target, SE_own) to the
  appropriate half unit. Use the actual target draw count from source
  and SE_target = SE_own sqrt(n_own/n_target) when unreported.
  SE of a mean is the sample standard deviation across draws divided
  by sqrt(n_own). Compute totals within each draw. For O/E use the
  derivative magnitude O/E² times SE(E). For a share derived from
  simulated means use the leave-one-draw-out jackknife of the entire
  normalized calculation, retaining covariance and clipping. Its SE
  is sqrt((n−1)/n times the sum of squared deviations from the mean
  of those leave-one-out values). Express share SE in percentage points.
* For a simulated p or share at 0, 1 or 1/(n+1) in either run use
  q = (hits_target + hits_own + 1)/(n_target + n_own + 2) and
  SE = sqrt(q(1-q)/n) for each arm, using hits from the source or
  the nearest implied count if needed. The all share is identically
  100% by normalization and must match exactly. No simulation allowance
  on deterministic rows. Require passing toys, failing mutations and
  byte-identical reruns.
