# T1414 · Line width and transcription marks near B one-off words

Base `9bf371ea095c35f031bbbd3a1fd686657f74f5dc`. Before counting
use only #1017, results/t338_339.md, T337's results/nulls/e1_sides.md,
tasks.csv:338–340 and findings.csv:361–362. Push the plan first.
Commit synthetic checks before any score. Commit the independent first
pass before inspecting any original code or dependencies. Use the
standard library, one process at niceness 10. The planted gibberish
control is fixed at the printed pass. No control reconstruction.

## Deciding rows

Every manuscript count, mean excess, difference, rate, ratio, permutation
p and call in results/t338_339.md decides, including the individual flag
rows. Check the F360 and F361 manuscript restatements at their own
precision, and both calls. T337 supplies a score definition only.

| Line | Quantity | High | Low |
|---|---|---:|---:|
| 3 | Band | top 20% | bottom 50% |
| 3 | Tokens | 404 | 1008 |
| 11 | Eligible lines | 151 | 333 |
| 11 | Mean excess | −0.71 | +0.42 |

| Line | Quantity | Difference | p | Call |
|---|---|---:|---:|---|
| 11, 15 | Width | −1.13 | .9400 | refuted |

| Line | Mark | High | Low | Ratio | p |
|---|---|---:|---:|---:|---:|
| 21 | Uncertain space | .072 | .125 | .57 | .9996 |
| 22 | Alternate reading | .059 | .040 | 1.50 | .1032 |
| 23 | Drawing gap | .050 | .027 | 1.85 | .1906 |
| 24 | Any | .168 | .182 | .93 | .9162 |

T339 line 27 is refuted. F360 repeats line counts, excesses and
difference above with p .94. F361 repeats all four rate pairs, plus
16.8% and 18.2% for any mark, ratios .93 and .57 for any mark and
uncertain space, and p .92, .10 and .19 for any mark, alternate and
gap respectively. Check the stated 5000 draws against the source.
Audit pool sizes, overlaps and exclusions separately.

## Blind choices

Use DATA/ivtff/ZL3b-n.txt in encounter order. Retain numeric panels
with header $L=B, paragraph P loci only. Keep @ and <%> starts, and
start at each page change. Strip comments, mark adjacent <-> gaps
before removing tags, split dots and commas with comma uncertainty
on either side, record bracketed alternatives before choosing the
first reading, retain letters inside braces. Discard tokens outside
lowercase letters. Count ckh, cth, cph, cfh, ch and sh before single
glyphs. Keep nonempty lines. Preserve page, locus and token index.

Count exact word tokens over all B lines. Require a unique type and
two neighbors within the line. For candidate t let x be the previous
word's last glyph and y the next word's first glyph. Sum natural logs
of P(x)/P(x|first(t)), P(y|x)/P(y), and P(y)/P(y|last(t)).
The E1 table gives the ratios but leaves the probability estimators
open. Initially use all within-line adjacent B edges, with half a
count per joint cell and consistent marginals. Sort ascending by
score, preserving occurrence order at ties. Use the first floor(N/2)
and last ceil(N/5) tokens provisionally. Leave the rest unclassified.

For T338, use middle lines only in paragraphs of at least four lines.
Count glyphs plus one space between consecutive words. Subtract the
median of all other middle widths in that paragraph, averaging the two
middle observations for an even sample. A high token overrides any
low token. Otherwise label low if present. Drop unlabeled lines from
the two-group comparison. Compute high minus low mean excess.

For T339 use the full selected token groups without the line test's
paragraph filter. Use the union of uncertain adjacent comma, bracketed
alternate inside and adjacent drawing gap. Count each flag and the union
once per token. Divide unrounded high rates by low rates. Do not add
a fused-word flag. Initially permute high and low membership among
labeled units within page, preserving group counts. Use high minus
low mean as the statistic, inclusive upper tail and add one to hits
and draws. Use seed 1414 and 5000 draws per test. After the blind
commit recover the actual population, smoothing, label unit, shuffle,
seed, draw counts and tie handling. Record each unstated convention
and effect. Judge under the reviewed convention. Report retained and
deleted brace contents side by side and use the logged loader if
only it reproduces the targets.

## Precision and decisions

* Counts and calls exact. Match the last printed digit of deterministic
  values before applying the rule. Half units are .005 for widths,
  differences and ratios, .0005 for decimal rates, and .05 percentage
  points for rates printed to tenths of a percent.
* Compare unrounded p to target within .00005 (report) or .005
  (findings) plus 4 hypot(SE_target, SE_own). Use the actual number
  of permutations in the reviewed source. For a tail or simulated
  share SE_own = sqrt(p_own (1-p_own)/n_own). If unreported, use
  SE_target = SE_own sqrt(n_own/n_target). If either run hits zero,
  one or its floor 1/(n+1), use (hits_target + hits_own + 1) /
  (n_target + n_own + 2) for p in each binomial SE. If needed use
  the target's exact hit count or infer the nearest feasible one
  under the reported estimator and note ambiguity. Deterministic
  rates receive no simulation allowance.
* Use the printed passing control. T338 supported at difference >= 1.5
  and p < .01, refuted below .5 or p >= .2, otherwise undecided.
  T339 supported at any-mark ratio >= 1.5 and p < .01, refuted below
  1.1 or p >= .2, otherwise undecided. Use unrounded results.
* Support the recount only if all deciding values match and both
  calls follow. Refute on a deciding mismatch with a concrete case.
  Report undecided if a required check cannot run. Save a sourced
  comparison per value. Require passing toys, mutation failures and
  byte-identical reruns.
