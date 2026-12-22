# T542 plan: do ring labels lengthen with angle, or only with the transcriber's order?

Written before any scoring. Data: `dl/ivtff/ZL3b-n.txt` only. Voynich-only. Script: `scripts/t542_ring_angle.py`.

## Hypothesis

A 15th-century scribe wrote each ring of labels clockwise and his labels grew as he went round. If so,
label length rises with clock angle measured from the ring's gap (a physical position on the page), and
a run of labels in a different layout (a column of jar labels, not a ring) shows no such rise, because
there is no ring to go round. The competing reading is that length rises with ZL locus order in any
label run (a transcriber or page-order effect, or a general drift within a run), so the ring is not special.

## Structure counted before scoring (no length statistic computed)

- Rings: the 32 rings of T517/T527 (`t517.parse` + `testable`; runs of 4+ loci of one L/R type with a
  clock on every locus).
- Ring position: degrees clockwise from the middle of the ring's largest gap between neighboring clock
  angles (all labels of the ring, readable or not; ties as below).
  The label's position is its midrank of that angle within the ring.
- Counted (amended before any scoring): the largest gap is tied within 1 degree (observed gaps come in steps of
  7.5 degrees) in 18 of the 32 rings, and it is the gap just before the first locus in only 10 of 32. The task did
  not say how to break ties. A tie broken by locus order would put locus order into the angle position, so ties
  go to the tied gap whose middle is nearest the T517 ring origin (10:03, F592), which uses clock angle only. Ties
  to the first or last gap in sorted angle are reported as exploratory sensitivity. An earlier count with ties to
  the last gap found angle order equal to locus order in 8 of 32 rings, with ties to the first in 4 of 32: the angle
  position is therefore a different position from locus order, not a repeat of T527. With the adopted tie rule, angle order equals locus order in 10 of 32 rings and the weighted
  Spearman of angle with locus position is .368 (structure counted before scoring; reported again in the results).
- Non-ring runs: consecutive loci of one locus type (type begins with `L`) on pages with `$I=H` or `$I=P`,
  one page at a time, broken by a page change or a different locus type; the `@` paragraph marker does not
  break a run. Runs of 4+ qualify. Counted: herbal 0 runs (the longest herbal label run is under 4), pharmaceutical
  22 runs, all locus type `Lf`. The herbal arm contributes nothing and is reported as empty.

## Units, cleaning, statistic (as T527)

- Label cleaning, glyphs (`vx.glyphs`) and glyph-count length come from `t527_ring_label_order` (`clean`, `glen`).
  Unreadable labels keep their position and are left out of the statistic.
- Statistic = mean over runs of the Spearman rho of glyph count against position (midranks), weighted by
  the number of readable labels. Null = labels permuted within each run, positions kept. Two-sided p.
- Ring test (angle): position = angle from the gap as above. 200000 draws.
- Non-ring test: position = ZL locus order within the run, same null. 200000 draws.

## Decision rule (fixed before running)

Let p_R and rho_R be the ring angle test, p_N and rho_N the non-ring test.

| Result | Verdict |
|---|---|
| rho_R > 0, p_R < .01, and p_N > .2 | favored (ring lengthening with angle; not seen in non-ring runs) |
| rho_R > 0, p_R < .01, and rho_N > 0, p_N < .01 | refuted (lengthening is general to ZL locus order, not specific to rings) |
| any control fails | control-failed, Voynich not scored |
| non-ring arm underpowered (control N1 below) | untestable |
| anything else (including p_R >= .01, or p_N in [.01, .2], or rho_N < 0 with p_N < .01) | undecided |

The task text gives the refuted rule as "both lengthen at p < .01". The ring side is read as one-sided in
direction (rho > 0), as in the favored rule.

## Controls (run first, output kept even if failed)

All on synthetic ZL-format files with the real layout (real clocks, real run sizes, real labels permuted within
each run to kill any real trend), read back through the same parser and scorer. 400 files per row, 2000
permutation draws per file, p < .01.

Ring arm:
- C0 code check: the locus-order statistic on the real rings equals T527's (+.165, to .001). Any mismatch fails.
- R1 planted lengthening by angle position (+1 glyph over the ring, trimming the early labels by
  floor(c)+Bernoulli(frac c), c = 1 - s, s = angle rank / (n-1); at least 1 glyph kept). Angle test finds p < .01 in >= 90%.
- R2 unplanted: angle test false alarm share <= .02 at p < .01.
- R3 (descriptive, no bar) separation: the same plant by locus order, scored by the angle test, and the plant by angle
  scored by the locus-order test. Shows how far the two positions are interchangeable.

Non-ring arm:
- N1 planted lengthening by locus order, +1 glyph over the run. Test finds p < .01 in >= 90%.
  Also +0.5 glyph (descriptive; the ring effect in T527 was about +.5).
- N2 unplanted: false alarm share <= .02 at p < .01; share with p > .2 reported.

If any of C0, R1, R2, N1 or N2 fails the Voynich is not scored. If only N1 fails because power is low, the verdict is untestable.

## Limits stated now

- The scribe's order of writing is not observed. ZL locus order and clock angle are two records of the page, and
  where they agree the test cannot say which one the scribe followed.
- A pharmaceutical jar-label column has a different layout and vocabulary from a wheel, so a difference between
  the arms is not by itself due to the ring.
- Anything computed after seeing the scores is labeled exploratory and is not used for the verdict.
