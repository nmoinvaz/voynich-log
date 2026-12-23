# T1648 · Independent recount of T1642

Base d78496e1. Target 0596e5ed, T1607 plan 14af6c4c. I wrote neither
T1642 nor T1624 and recall no T1642 code. Use only #1251, those plans,
the target README and tasks.csv:1608,1643. After pushing this plan,
check the GC mapping digest against T1607 and read only that mapping
as input data with the two transcriptions. Commit and push blind counts
before reading any original code, imports, logs or further results.
Measure positions only. Use one worker at niceness 10. Time a single
bootstrap pass on a shuffled control before the full run.

## Construction

- Verify the published digests of DATA/ivtff/GC2a-n.txt and IT2a-n.txt.
  Read page language from $L. Use all P loci in file order. Start a
  paragraph on <%> and end it on <$>. Exclude incomplete paragraphs
  and paragraphs shorter than three P lines. Keep every locator for
  paragraph length. Log counts before and after selection.
- Remove comments. Convert drawing gaps to separators, remove markup,
  take first alternatives, keep brace contents, strip whitespace and
  apostrophes, split on dots and commas. Use the GC mapping in
  results/t442/t442b_tables.json, longest match first, preserving
  unknown characters. IT is already EVA. Count cth, ckh, cph, cfh,
  ch and sh as one each, otherwise one character per glyph including ?.
- Exclude words with ? or ! from positions on a line. Use only
  internal kept words on @ or + lines with at least four kept words.
  All words including the excluded ones and all lines count for c.
  Record type counts on this sample before deriving any positions.
- Require 30 internal tokens on each side. Match initial ch to sh,
  initial o to qo and each single t substitution to k. Keep one row
  per token and matching twin, including multiple memberships. Use
  separate lists per reading, fixed across subgroups and resampling.
- r is zero-based kept index divided by kept count minus one.
  c is glyphs strictly before the word divided by all paragraph glyphs.
  Remove only the word's own length from the denominator in the own-out
  variant. Drop first-line rows only in the no-first variant.
- Recenter the first-form indicator by twin in each fit. Residualize
  both predictors by glyph family for pooled and separate fits, by
  twin in the alternate fit. Solve the two normal equations. Resample
  all eligible paragraphs of each subset with replacement 1000 times,
  seed 1642 per fit, recomputing means with paragraph multiplicities.
  Use the 25th smallest and 25th largest slopes. Take the standard
  deviation of the bootstrap slopes and half the interval width.
- For each GC copy, shuffle eligible internal words within lines,
  preserving dropped and edge positions, then lines within paragraph.
  Rebuild both predictors. Use seed 1642:<arm>:<k> with k starting
  at zero and append :plant for flips. For twin A fraction p, use
  d = size times predictor minus its twin mean times size. Flip B to A
  with probability d/(1-p) for positive d, A to B with probability -d/p
  for negative d. Keep positions fixed. Run the two required controls
  first. The extra large arm has no README result or decision role.

## Targets

| Gate | Size | Copies | Bar | Count |
|---|---:|---:|---:|---:|
| planted_c, c interval excludes zero | .0528 | 20 | 18 | 20 |
| planted_r, c interval contains zero | .04 | 20 | 18 | 19 |

| Deciding GC all lines | Estimate | Low | High |
|---|---:|---:|---:|
| c | +.070 | +.0407 | +.1001 |
| r | +.1514 | +.1184 | +.1822 |

Also check the summary at three places (.041, .100, .151), smallest
family ch/sh with 19 twins against five, and the plan's 14001 GC rows.
Check the amended rule. Failure of either gate stops real scoring.
Too few twins gives undecided. A wholly positive c interval supports
build-up. If it contains zero, lies within ±.03 and the r interval is
positive, refute. Otherwise mixed. No claim of a cause.

| Sample | ch/sh | o/qo | t/k | Pooled c |
|---|---:|---:|---:|---:|
| GC | .237 | .070 | -.106 | .070 |
| GC A | .329 | .068* | -.122* | .164 |
| GC B | .187 | .072 | -.096 | .046 |
| GC no first | .087 | .054* | -.015* | .043 |
| GC own out | .236 | .066 | -.102 | .068 |
| GC twin predictors | .239 | .071 | -.108 | .070 |
| IT | .262 | .066 | -.129 | .064 |
| IT no first | .081 | .038* | -.040* | .026* |

Stars denote inclusion of zero. Check all of these, the no-first
pooled intervals GC [.004,.082] and IT [-.014,.064], and repeated
claims at their stated precision. Check the forecast from type counts
using within-twin Bernoulli variance and predictor variance 1/12.
Check forecast SE .0137 and half-width .0269, realized SE about .0152
and half-width .0297. Distinguish the original plant .04 and band
±.02 from the amended values. Commands, versions, dates, issue IDs,
historical exit codes and repeat metadata are provenance, not sample
measurements. Record our own exits and byte comparison.

## Comparison

Exact counts, fixed settings, names and calls match exactly. Round
deterministic estimates to each printed place. For draw-based values
allow four times the square root of the sum of both squared simulation
SEs plus half the last printed digit. Use actual target draw counts
on review. For control counts use binomial share SE times copies.
At 0, 1 or 1/(draws+1) in either arm use the pooled rate
(hits_target + hits_own + 1)/(n_target + n_own + 2) for both variances,
dividing by each run's n. Compare a one-copy gate difference by this
rule and report the actual gate too. For bootstrap endpoints, width
and SD use the SD of each statistic over 1000 resamples of the slope
draws with seed 1648. Use the same distribution for a target without
saved draws at its actual draw count. For zero inclusion inspect the
relevant endpoint within this allowance. Check hash seeds 0 through
4 if iteration affects values and judge by the observed spread.

Deciding rows are the amended settings, control counts and gate
outcomes, minimum twin count and family, all-line pooled GC slopes,
intervals and the call. Other values are diagnostic. Judge under the
reviewed conventions and list each resolution with its effect.
If only the historical loader works, judge it and report both.
Support the recount if all deciding rows match and the gates and call
follow, refute for a concrete deciding failure, or mark undecided
if a required check cannot run. Stop and report bugs. Run twice
and compare output bytes.
