# T1459 · Rare final b and cross-half stroke counts

Base `3f2a26d37511ce490025ffaae74b93dc1beb7bff`. Before counting
use only #1062, results/t421b/t421b.md, results/t421c/t421c.md,
tasks.csv:422 and findings.csv:472–473. Push this plan, commit toy
checks before scoring, commit blind results before reading the original
code or its imports. Report control failures before interpretation.

## Frozen targets and decisions

T421b lines 3–15 and 26, the primary repeats on line 30 and in F471
decide. Check the threshold of 200 final tokens, candidate set
l m n o r s y, ZL b count 15 (A 13, B 2), 200 trials per plant,
all plant cells, control pass, four log likelihoods, winner y,
support .65 and the undecided call. The three 15-token powers repeat
as 99%, 82%, 87%. F471 repeats n 15, power range .82–.99, y and n
scores and .65 support. Descriptive and exploratory checks do not
decide. Check all ending cells below, the listed b tokens and the
line 32 comparisons including the examples and F471 repeats.

| Plant | n = 15 | n = 30 | n = 60 | n = 120 |
|---|---:|---:|---:|---:|
| `n` | 0.99 | 1.00 | 1.00 | 1.00 |
| `y` | 0.82 | 0.98 | 1.00 | 1.00 |
| `other` | 0.87 | 0.90 | 0.97 | 0.95 |

| Transcription | Words with e right before the last glyph | Last glyph (share) |
|---|---:|---|
| ZL | 4527 | `y` 0.792 (3586), `o` 0.082 (373), `s` 0.055 (247), `d` 0.041 (185), `e` 0.005 (23), `k` 0.005 (21), `g` 0.004 (18), `b` 0.003 (15), `t` 0.003 (12) |
| IT | 4526 | `y` 0.793 (3587), `o` 0.082 (369), `s` 0.055 (250), `d` 0.042 (192), `e` 0.005 (23), `k` 0.004 (19), `g` 0.004 (16), `n` 0.003 (14), `r` 0.003 (13) |

| Candidate | y | n | l | r |
|---|---:|---:|---:|---:|
| Mean log likelihood | −5.80 | −5.92 | −6.07 | −6.08 |

ZL b list in report order, including duplicates

cheeb, cheeb, cheeb, cheeeb, choteeeb, ctheeb, oeeeb, okshodeeeb, oleeeb, oteeeb, qokeeeb, sheeeb, soeeb, tcheeb, ykeeb.

| Exploratory quantity | Value |
|---|---|
| IT b, IT en, ZL en | 0, 14, 3 |
| IT en aligned, ZL eb among those | 8, 7 |
| IT forms paired to ZL b by final replacement | cheen ×3, oteeen, choteeen, okshodeeen, oeeen, cheeen, ctheen, qokeeen, tcheen |
| ZL y / o / s / d / b after e | 79% / 8% / 6% / 4% / .3% |

T421c lines 3–27, both calls at line 38, the nonexploratory repeats
on lines 42–44 and F472 decide. Check all calibration and control
cells, page support counts, and B ZL cross-half X and z as the only
primary comparison passing its control. The other cross-half scores,
secondary within-half and same-glyph summaries, full-page diagnostics
outside calibration, A manuscript comparisons and the T421c2 recheck
are checked but do not decide. The repeated B calibration targets
remain deciding. No inference from an arm whose control fails.

| Transcription | s | Plant mean full-page z | Voynich full-page z |
|---|---:|---:|---:|
| ZL | 0.050 | +0.57 | +2.99 |
| ZL | 0.075 | +0.91 | +2.99 |
| ZL | 0.100 | +1.90 | +2.99 |
| ZL | 0.125 | +2.53 | +2.99 |
| ZL | 0.150 | +3.08 | +2.99 |
| IT | 0.050 | +0.32 | +2.90 |
| IT | 0.075 | +0.35 | +2.90 |
| IT | 0.100 | +1.52 | +2.90 |
| IT | 0.125 | +2.70 | +2.90 |
| IT | 0.150 | +3.05 | +2.90 |

| Transcription | Layout | s | Negative: share z < 2 (mean z) | Positive: share z >= 2 (mean z) | Pass |
|---|---|---:|---|---|---|
| ZL | B | 0.150 | 0.98 (-0.11) | 0.84 (+2.90) | pass |
| ZL | A | 0.150 | 1.00 (-0.11) | 0.46 (+1.72) | FAIL |
| IT | B | 0.150 | 0.98 (-0.03) | 0.78 (+2.74) | FAIL |
| IT | A | 0.150 | 1.00 (-0.08) | 0.34 (+1.58) | FAIL |

| Transcription | Layout | Pages | X (cross-half, cross-glyph r) | z | Full-page e-i r (z) | e first-second half r (z) | i first-second half r (z) | Within-half e-i r (z) |
|---|---|---:|---:|---:|---|---|---|---|
| ZL | B | 66 | +0.189 | +3.06 | +0.215 (+2.99) | +0.482 (+1.50) | +0.579 (+3.71) | +0.144 (+2.57) |
| ZL | A | 38 | +0.326 | +1.46 | +0.310 (+0.83) | +0.205 (+0.50) | +0.147 (-0.10) | +0.189 (-0.48) |
| IT | B | 66 | +0.166 | +2.60 | +0.201 (+2.90) | +0.528 (+2.00) | +0.575 (+3.68) | +0.144 (+2.64) |
| IT | A | 38 | +0.217 | +0.65 | +0.227 (+0.32) | +0.234 (+0.90) | -0.062 (-0.56) | +0.110 (-0.60) |

| Repeated or additional targets | ZL | IT |
|---|---|---|
| B calibrated share | .15 (15%) | .15 (15%) |
| Plant z / actual z | 3.08 / 2.99 | 3.05 / 2.90 |
| B power, bar 80% | 84% | 78% |
| A pages, power range .34–.46 | 38, .46 | 38, .34 |
| B X, z, pages | .19, 3.06, 66 | .17, 2.60, 66 |
| Plant mean z | 2.90 | 2.74 |
| Within-half r and z | .14, 2.57 | .14, 2.64 |
| i r and z | .58, 3.7 | .58, 3.7 |
| e r and z | .48, 1.5 | .53, 2.0 |
| A X and z | .33, 1.46 | .22, .65 |
| Recheck 200 draws, power and bounds | .84 [.79,.90] | .74 [.68,.80] |

F472 repeats IT B power .78 against .80, A .34–.46, negative 98%,
IT recheck .74 [.68,.80], B cross-half r and z, and within-half
r .14. Both B and A are control-failed. Score the recount supported
only if every deciding value, gate and call follows. Refute on a
deciding failure with a concrete case. Undecided if required
verification cannot run. Exclude earlier leads in the task row.

## Blind reconstruction

* Read DATA/ivtff/ZL3b-n.txt and IT2a-n.txt in file order. Numeric
  A/B panels, nonempty P lines. Select first bracket variants, split
  at drawing gaps, commas and dots, strip tags, retain brace contents,
  reject words outside lowercase letters. Read cth ckh cph cfh ch sh
  before singles. Retain loci, pages and indices. Compare deletion
  after source review and judge under the logged reading if needed.
* For T421b count all ZL final glyphs. Initially use the first glyph,
  full glyph length, first/middle/last place, and line word count
  as categorical features. Estimate conditional probabilities by
  candidate with add-one smoothing across each feature alphabet.
  Equal priors, mean sum of natural logs. Use 200 plants per size
  sampled without replacement, uniform other candidate per draw.
  Resample b-bearing pages with replacement 1000 times for winner
  support. Provisionally gate at .80 for all three own-size plants
  and require .95 support to name a closer. Count ends after e
  directly. Align provisionally by shared locus and word index.
* For T421c group by quire, language, hand and illustration type.
  Split ordered lines at floor half. For each glyph separately
  take the longest run per containing word and subtract its layout
  mean length. Require five tokens per glyph per half. Average
  residuals within halves. Use Pearson correlations and their mean
  across the two directions for X. Permute second halves together
  within strata for X and glyph persistence, i pages for full and
  within correlations. Standardize by the null mean and population
  SD. Start with 2000 permutations. For controls permute i pages,
  then share a random ±1 shift per page on independently selected
  runs with probability s, clipping at one. Try all five printed
  shares, provisionally ten calibration trials each and the first
  meeting the B full z. Use 50 trials per group, provisional 100
  permutations per synthetic z, 200 extra B trials for the recheck.
  Use seed 1459. Gate provisionally at .95 negatives below 2 and
  .80 positives at least 2. Require both readings before a joint
  call. Recover all actual choices, thresholds, random streams and
  draw counts only after the blind commit.

## Precision

Counts, membership, calls and gates exact. Deterministic shares,
correlations and log likelihoods must round to the last printed digit.
Half units are .0005, .005 and .05 for three, two and one decimals,
.5 percentage point for whole percentages and .05 point for tenths.
For simulated values add 4 hypot(SE_target, SE_own) to that half unit.
Use actual reviewed draw counts. Unless reported, SE_target =
SE_own sqrt(n_own/n_target). Use the same scale as the comparison.

* For p, support and plant proportions use sqrt(p(1−p)/n). When
  either run is at 0, 1 or 1/(n+1), use q = (hits_target +
  hits_own + 1)/(n_target + n_own + 2) and sqrt(q(1−q)/n)
  per arm. Use exact hits when recovered, otherwise nearest implied
  hits from the most precise printing. Use proportion SE for recheck
  bounds derived by a binomial formula.
* For null z use the sample SD of the influence values
  −u − z(u²−1)/2 divided by sqrt(n), where u is a standardized
  null observation. For a mean of simulated z scores use sample SD
  across independent trials divided by sqrt(trials). For resampled
  quantiles use endpoint SD across ten equal batches over sqrt(10).
  Compare exact unrounded rates to the decision thresholds.
* Record each comparison, tolerance and deciding flag. Require toys
  passing, mutations failing and byte-identical reruns.
