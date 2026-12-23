# T1121 · ZL B at a line break

**Supported for reproduction.** T823 remains undecided, untestable by
its own rule. The penultimate and final word do not clear the prerequisite
for asking if a length tie resets across the break. This covers only the
ZL B line-break arm of F908. No other reading, arm or original control was run.

| Quantity | Published | Recount | Three MC standard errors |
|---|---:|---:|---:|
| Line pairs | 1,693 | 1,693 | exact |
| W within line | +.011 | +.011129378 | .002457 |
| W p | .34 | .343 | .045058 |
| X across break | −.008 | −.008478107 | .002305 |
| X p | .64 | .638 | .045615 |

Tolerances in [checks.csv](checks.csv) measure simulation noise on the
recount alone. For an effect use three times the sample standard deviation
of the scaled shuffle statistic divided by the square root of the number of
draws. For a tail use the binomial formula in [the plan](plan.md). W p
exceeds .05, so the X estimate is descriptive.

## Draw agreement

The recount implements the original stream. Both unrounded effects agree
with T823's score.json within 1e-12. Both tail counts agree exactly. The
archive has no per-draw vector for a byte comparison of the random sequence.
The last bits of the effects differ. This implementation centers in rational
arithmetic and then uses plain Python sums. [draws.csv](draws.csv) separates
the full-precision comparison flags from the check of the draw count.

## Unstated steps

Count each row as a plan defect. T823 uses the same T806 and T817 conventions
I saw for T1112. I read the T823 reset implementation for these details after
freezing the toys. Other prior work is disclosed in the plan. No reviewed
code was executed or imported. PCG64 arithmetic is from my T1031 recount.

| Step | Convention used |
|---|---|
| Input | Nonempty P loci in file order. First alternative, drop tags, braces and apostrophes. Preserve slots for unreadable words. |
| Word boundaries | Require the last junction on the upper line to have a period and no drawing gap. A comma alone fails. Earlier gaps do not remove the line. |
| Role overlap | First wins on a singleton. First and last precede penultimate on short lines. |
| Scaling | Use the geometric mean of the two observed residual mean squares on the actual triples. Hold it fixed for all draws. |
| Generator | Random on `823 null ZL line break` supplies a 64-bit seed to PCG64. |
| Permutation | Draw a uniform per readable slot in encounter order. Assign each cell's residuals in original order to destinations in increasing uniform order. |
| Tail | Count unscaled products within 1e-12 below the observation as ties on the upper side. Add one to the numerator and denominator. |

## Gate and replay

The first residual toy differed from −1 by floating-point roundoff. Computing
the page difference as one fraction still rounded at the role step. Keeping
both subtractions rational passed the original exact expectation before any
real score. The mutation admits a doubtful final space and must exit 1.

The only data file is `/Users/nathan/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.
From the worktree root on this host run

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1121_recount.py --toy --verify
nice -n 10 python3 -I -B scripts/t1121_recount.py --verify
nice -n 10 python3 -I -B scripts/t1121_recount.py --mutate
```

Omit `--verify` on the first two commands to regenerate in order.
