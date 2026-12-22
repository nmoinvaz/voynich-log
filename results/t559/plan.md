# T559 plan: ring labels lengthen with clock angle (registered angle test alone)

Written before any ring statistic was computed under the tie rule below. Data: `dl/ivtff/ZL3b-n.txt` only.
Script: `scripts/t559_ring_angle_registered.py`, which imports `scripts/t542_ring_angle.py` unchanged.

Prior state: T542 (F623) ran its controls, the non-ring arm failed, and the manuscript ring angle statistic
was never scored. Only T527's locus-order rho (+.1649, p .003) is known for the real rings.

## Hypothesis

A 15th-century scribe wrote each ring of labels clockwise, starting where the ring's gap ends, and his labels
grew as he went round. Label length then rises with clock angle measured from the gap, a physical position on
the page. The competing reading is that angle adds nothing beyond ZL locus order (T527), which tracks the
transcriber's numbering as well as the scribe's path.

## Tie rule (fixed now)

The ring's start is the middle of its largest gap between neighboring clock angles. Gaps within 1 degree of the
largest are tied (18 of 32 rings, T542). The tie goes to the first tied gap clockwise from the top: clock angle
0 is 12:00, angles increase clockwise, and the gaps are ordered by the sorted angle of the clockwise boundary
where each gap begins. This is `gap_positions(angles, "first")` in T542, stored as `pos_first`. It uses clock
angle only, never locus order. The T542 default (tie nearest the T517 origin 10:03) is not used for the verdict.
Sensitivity: the last tied gap (`pos_last`) and the T542 default (`pos`), reported only.

## Statistic

T542's: weighted mean over rings of the Spearman rho of label glyph count against the midrank of angle position,
weights = readable labels; unreadable labels keep their position and are left out. Cleaning, glyph count and
midranks as T527. Null: labels permuted within each ring, positions kept; 200000 draws; two-sided p; seed 559.

## Decision rule (fixed before running)

| Result on the 32 rings, tie to first | Verdict |
|---|---|
| rho > 0 and p < .01 | favored |
| p > .2 | refuted |
| anything else (including p in [.01, .2], or rho < 0 with p < .01) | undecided |
| a control below fails | control-failed, ring statistic not scored |

## Controls (run first, output kept even if failed)

Synthetic ZL-format files with the real layout and clocks, real labels permuted within each ring to remove any
real trend, read back through the same parser, scored at the fixed tie rule (`pos_first`). 400 files per row,
2000 permutation draws per file, p < .01 two-sided, 4 workers.

- C0 code check: locus-order statistic on the real rings equals T527's +.1649 (to .0005). Mismatch fails.
- R1 planted lengthening by the `pos_first` position (+1 glyph over the ring, as T542). Required >= .90 with p < .01.
- R2 unplanted. Required <= .02 false alarms at p < .01.
- R3 (descriptive, no bar): plant by locus order scored by angle; plant by angle scored by locus order.

## Descriptive (not used for the verdict)

- Rings where angle order differs from locus order: T542 counted 22 of 32 under its default tie rule. Under the
  fixed rule the count can differ, so both are given: the 22 (`pos`) and the rings that differ under `pos_first`.
  For each set, the locus-order rho and p (200000 draws), and the angle rho and p for the same set.
- Weighted Spearman of angle position with locus position, at the fixed rule.
- Sensitivity of the full-ring angle test to the last-tied rule and to the T542 default.

## Limits

- The scribe's order of writing is not observed. Where angle order equals locus order the test cannot tell which
  one he followed.
- A favored verdict says length rises with angle from the gap in these rings. It does not exclude a transcriber
  effect that happens to correlate with angle; the descriptive split shows how much rests on rings where the two differ.
- Anything computed after seeing the scores is labeled exploratory.
