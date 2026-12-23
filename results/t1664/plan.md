# T1664 · Paragraph fraction or amount written

Issue #1267. Base d0589e3c6e0b8e2e0fd786ae3b81c23a1f8a88a2.
New measurement. No decoding. This plan precedes the count stage
and any fit. Append the design forecast before controls or scoring.

## Class decision and exposure

On 2026-12-23 at 19:21 UTC the coordinator clarified the optional
class rule before any fit. **Exclude the twelve T1633 classes.**
T1633 used a sign-free statistic. Its lists cover GC2a but give no
committed direction for a common positive slope. Arbitrary coding
can cancel effects when pooled. Orienting them by measured drift
would select signs from the outcomes. Only T1659's three classes
enter in both readings. Use T1642 signs throughout.

I reviewed T1642's code for T1648 after committing the blind pass.
I know its relative slope, its weakening without first lines and
the opposite t/k direction. I also saw T1659's reset result and
T1633's class report. None supplies a joint relative and absolute
fit. This test uses the same pages as earlier work.

## Fixed sample

Use GC2a-n as deciding and IT2a-n as exploratory from DATA/ivtff.
Use T1659's T1647 loader and unchanged committed lists from
results/t1642/pairs.json, separately for each reading. Render GC
using the committed T442 table. Use pages with at least two
paragraphs each spanning at least three paragraph lines. Include
only such paragraphs. Count all their paragraph glyphs, including
words excluded from the line index and short or unscored lines.

Use internal words on @ and + paragraph lines with four or more
kept words. Reject native ! or ? and rendered ?. Each matching
twin membership gets a row. Record the full paragraph distribution,
including units with zero memberships. Report distinct token
counts separately from membership counts. Commit counts before
the power calculation. Do not use real outcomes in a fit unless
both gates pass.

## Predictors and target

| Symbol | Definition |
|---|---|
| r | zero-based kept word index divided by kept count minus one |
| c_rel | glyphs strictly before the token over paragraph glyphs |
| c_abs | glyphs strictly before the token over the reading's median paragraph glyph count, capped at three |

The median is the ordinary unweighted median of all qualifying
paragraphs in that reading. Freeze it for subsets, shuffles and
resamples. The short group includes ties at the median. Long
means strictly longer. The outcome is one for ch, o or t, zero
for sh, qo or k, minus the mean of the corresponding twin. Fit
the three predictors jointly with one intercept per class. Center
predictors within class, as in T1647. Use 1000 bootstrap samples
of whole paragraphs with replacement, seed 1664, redrawing as
many paragraphs as entered the fit. Recompute means in every
resample. Endpoints are the 25th smallest and 25th largest slopes.

## Power from design and counts alone

Use T1647's design standard error without its fitted calibration
factor. That factor uses observed intervals on earlier manuscript
data. Here no measured slope or residual enters the forecast.
For each design row center predictors within class to get u and
within twin to get v. Let p be the first-form fraction from that
twin's counts alone. Use M = sum u u' and B = sum p(1−p) v v'.
The standard errors are square roots of the diagonal of
inverse(M) B inverse(M). Report predictor correlation after class
centering. With a plant of .08 on one axis and zero on the other,
use T1647's two-tailed normal approximation to interval exclusion,
Phi(.08/SE − 1.96) + Phi(−.08/SE − 1.96), for the planted slope.
The forecast ignores cluster inflation and shared-word dependence.
A GC2a arm below .97, a singular deciding design or an unestimable
deciding arm stops the study as control-failed. No observed fit
or planted control follows a forecast miss.

## Controls and decision

If powered, shuffle kept interior words within lines and lines
within each paragraph, preserving edges and excluded slots as
in T1642. Never move a paragraph to a different page. Use separate
seeds 1664:rel:k and 1664:abs:k with k from zero. Add :plant for
the label flips. Rebuild both predictors after shuffling. Plant
one slope at a time. For d = .08 times the planted predictor
minus .08 times its twin mean, flip a partner to the first form
with probability d/(1−p) when positive, or the reverse with
probability −d/p when negative. Use one draw per row in source
order. An infeasible plant cannot demonstrate control success.

For each arm require its own interval to exclude zero in at least
18 of 20 copies. Report the other slope's exclusions and mean
as spill, without a bar. Commit and report controls before
scoring. A missed gate is control-failed. With gates passed,
the pooled GC2a intervals decide. Support when only b_rel excludes
zero, refute when only b_abs excludes zero, otherwise mixed. Apply
the literal exclusion rule and state the direction. No causal
conclusion follows from either coefficient.

Report each class, Currier A and B, and short and long paragraphs
separately as diagnostics. IT2a and subgroups cannot change the
verdict. Mark a singular subgroup unavailable. Repeat reached
stages and compare output bytes. Use fixed ordering, one process
at niceness 10, and check hash seeds 0–4 if unordered iteration
can matter. No change of threshold after any measured value.

## Design-only forecast

The counts and length distribution were committed at b056f90f.
Each twin's first-form count was retained, but the assignment
to individual rows was replaced before computing design errors.
No observed response was fitted. No correction from an earlier
fit enters these powers.

| Reading | Median glyphs | Rows | Correlation | SE rel | SE abs | Power rel | Power abs |
|---|---:|---:|---:|---:|---:|---:|---:|
| GC2a | 177 | 13028 | .60823 | .019140 | .007070 | .98678 | ≈1 |
| IT2a | 179 | 12521 | .57782 | .019115 | .006336 | .98697 | ≈1 |

The correlation is between relative and capped absolute position
after removing class means. Both GC2a arms exceed .97. The
absolute power rounds to one at machine precision. It is an
approximation. Proceed to the separate planted controls only.
