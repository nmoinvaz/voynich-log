# T560 plan: do non-ring labels lengthen with the transcriber's locus order?

Written before any length statistic was computed on the manuscript. Data: `dl/ivtff/ZL3b-n.txt` only. Voynich-only.
Script: `scripts/t560_nonring_labels.py` (imports T542, T527, T517 code). Counts: `counts.md`.

## Hypothesis

T527 (F609) found that labels of the 32 rings lengthen with ZL locus order (rho +.165, p .003). A 15th-century scribe
who wrote a ring clockwise and let his labels grow as he went would give that. The competing reading is that labels
lengthen with locus order everywhere, a drift within any run of labels or an effect of how the transcription numbers
them, so the ring is not special. Labels that are not in a ring have no wheel to go round, so locus order in them is a
page-order record only.

## What favors what

| Result in the non-ring arm | Reading |
|---|---|
| rho > 0 and p < .01 | favored: labels lengthen with locus order outside rings too, so T527's ring effect may be an order artifact |
| p > .2 | refuted: no lengthening outside rings; the ring effect is not a general order effect |
| anything else (p in [.01, .2], or rho < 0 with p < .01) | undecided |
| controls fail (power below .90, or false alarms above .02) | untestable (power) or control-failed; the manuscript is not scored |

The test can deliver both outcomes only if the arm detects a planted lengthening the size of the ring effect. That is
the control, run first.

## Statistic and null (as T542, imported)

Label glyph count (`t527.glen`) against position in the run (locus order, `loc` = index in the run), Spearman rho
(midranks) per run, mean weighted by readable labels. Null: labels permuted within each run, positions kept. Two-sided
p. Unreadable labels keep their position and are left out. Final score: `t542.test`, 200000 draws. The controls use a
numpy permutation null with the same statistic (checked against `t542.stat` and the pure-Python null sd in `counts.md`).

## Non-ring label loci

A label locus has a type starting with `L`. A ring locus is one in a ring of T517/T527 (32 rings: 28 `Lz` zodiac rings and
4 `Ri`/`Ro` text rings). Counted: 1028 label loci, 298 in rings, 730 outside. Non-ring label loci are all label loci not in
a ring, in every section (A, B, C, H, P, T, Z). A run is 4 or more consecutive non-ring label loci on one page.

## Candidate arms, counted before any test (`counts.md`)

Axes, all fixed now:

- Run rules R1 to R6: R1 strict (T542 baseline, any other locus breaks the run); R2 other locus types ignored, a change of
  L type breaks; R3 other locus types ignored, all L types on a page one run; R4 one run per (page, L type); R5 = R2 with
  `@` breaking; R6 = R3 with `@` breaking. The task's rule (interruptions by other locus types ignored) is R2 to R6.
- Section sets: ALL, noP (all but pharmaceutical), and each single section A, B, C, H, P, T, Z.

That is 6 x 9 = 54 arms. Counts of runs of 4+ and labels are in `counts.md`. Arms with fewer than 150 labels are not
power-tested (a structural bar fixed now; T542's 161-label arm had power .08 at +0.5). That leaves 20 arms:
R1/R2/R3/R4 x {ALL, noP, C, P}, plus R5 and R6 x {ALL, noP}.

## Controls and arm choice (by power alone)

Controls are synthetic: the real run layout, real labels permuted within each run (this kills any real trend), then a
planted lengthening by locus order as T542's `plant`: early labels lose floor(c) + Bernoulli(frac c) glyphs, c = amount
x (1 - rank/(n-1)), at least 1 glyph kept.

- Primary planted size: +0.5 glyph in total over the run, the size of the ring effect (mean length 6.4 to 6.9 in T527) and
  the convention of T542, whose arm had power .08 at that size.
- The rule text says "+0.5 glyph per position step". Read literally that is +0.5 on every step, +4.5 over a run of 10, nine
  times the ring effect. It is reported as a descriptive row (`step`), not used for the bar. The bar uses the
  primary size so that a null result means "no effect as large as the ring's".
- Stage 1, screen: 20 arms, 150 files per row, 1000 draws, rows unplanted and +0.5. Stage 2: the 6 arms with the highest
  +0.5 power in stage 1, 400 files, 2000 draws, rows unplanted, +0.5, +1, step. The arm is the one with the highest +0.5
  power among those with false alarm <= .02 (ties to more labels). Its choice uses no real length statistic.
- Stage 3, confirmation: the chosen arm on fresh seeds, 400 files, 2000 draws. Bar: power >= .90 at +0.5 and false alarm
  <= .02 at p < .01. This guards against the optimistic bias of picking the best of many.
- If the confirmation fails, the verdict is untestable and the manuscript is not scored. No other arm is tried after that.
- Code checks: R1 on pharmaceutical reproduces T542's 22 runs and 161 labels; the fast scorer equals `t542.stat`.

## Limits stated now

- Pooled arms mix label types and layouts (jar labels, plant-part labels, astronomical labels). A drift could come from
  type order within a page rather than from the scribe's path. The within-run permutation null does not remove it. A
  positive result would therefore not by itself say the ring effect is an artifact.
- Ring-like layouts that fail T517's test (no clocks on all loci, fewer than 4) stay in the non-ring arm.
- Anything computed after seeing the manuscript score is exploratory and not used for the verdict.
