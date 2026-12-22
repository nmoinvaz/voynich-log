# T905 plan · independent recount of T898

Written before any check. Sources read: results/t898/plan.md and README.md only.

## Hypothesis
T898's score.csv rows (label/running flag counts, matched counts, expected
flags, MH odds ratio, exact upper p) follow from its stated rule, recomputed
without its code.

## Method (from the T898 text)
- Readings: ZL3b-n.txt and IT2a-n.txt. fRos admitted (all pages), plus fRos removed.
- Tokens: L = words on label lines (locus type L), P = words on running-text
  lines (locus type P), all pages, singletons kept.
- Split on '.', ',' and drawing gaps <-> <~> as boundaries. Keep only [a-z?]+.
- Flag: token has one or more '?'. Flagged once however many '?'.
- Glyph length: count of glyph units with each '?' as one unit.
- Stratum: page x glyph length. Informative: both groups present and flags
  vary (0 < d < a+b). Else the flag count is fixed and contributes nothing.
- Exact test: given a targets, b controls, d flags in a stratum, weight x
  flagged targets by C(a,x)*C(b,d-x). Convolve across informative strata.
  Upper tail P(X >= observed), inclusive. Expected = sum of a*d/(a+b).
- MH odds ratio = sum(x*(b-d+x)/n) / sum((d-x)*(a-x)/n)... (standard
  Mantel-Haenszel over informative strata, n=a+b).
- Full coverage = all L/P tokens (label flags/words, running flags/words).
- Matched = tokens in informative strata.

## Compare
Every row of results/t898/score.csv: counts exactly (targets, controls,
target_flags, control_flags, informative, matched_*), expected and MH to
the printed precision, upper_p to 3 significant figures. Also the README
tables (flags, expected, OR, p) and the numeric-pages rows (fRos removed =
pages with numeric names only).

## Decision rule
- supported: every decisive number (the four `all` rows' matched counts,
  expected, MH, upper_p, and the coverage counts) reproduces, with unstated
  steps taken from the reviewed code.
- refuted: a decisive number fails under that reading; give the concrete case.
- undecided: a check cannot run.

## Unstated steps
Expected to need the reviewed convention: glyph units (cth ckh cph cfh ch sh),
apostrophes, [a:b] and {..} markup, commas, drawing gaps, fRos page set,
locus types counted as L/P (R, C excluded?). Each is listed in unstated.csv.
A plan gap is a plan defect, not a failing check.

## Nulls
The test is exact (no Monte Carlo). The controls (200-draw simulation in
T898 trials.csv) are not recomputed.
