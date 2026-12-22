# T941 · Do readers disagree more on benched k and t?

**Refuted at the tested strength.** ZL3b and IT2a disagreed on eight
benched forms against 8.08 expected after accounting for page and
position in the word. The [registered test](plan.md) required at least
13 bench disagreements. It had 91.35% power for a threefold increase in
the conditional odds. A smaller effect remains possible.

| Sample | Benched (ckh or cth) | Rate | Plain (k or t) | Rate | Expected bench disagreements | Upper p |
|---|---:|---:|---:|---:|---:|---:|
| A and B | 8 / 1,125 | 0.711% | 56 / 8,917 | 0.628% | 8.08 | .5804 |
| A | 3 / 584 | 0.514% | 14 / 2,373 | 0.590% | 4.03 | .8402 |
| B | 5 / 541 | 0.924% | 42 / 6,544 | 0.642% | 4.06 | .3821 |

Only the pooled result decides. Each fraction gives disagreements over
eligible sites. The test fixes the number of sites of each kind and the
total number of disagreements within each [group](strata.csv) defined
by page and whether the glyph starts its word. The [scores](score.csv)
use the [exact probability](tails.csv) of at least the observed number
of bench disagreements under uniform reassignment of those flags.

## Coverage and limits

| Selection step | Count |
|---|---:|
| Distinct A/B paragraph line keys in either reading | 4,024 |
| Without a unique pair | 1 |
| Paired lines with unequal token counts | 1,145 |
| Paired lines with equal token counts | 2,878 |
| Word positions on those lines | 23,499 |
| Positions passing all word and glyph checks | 10,042 |

The [comparison](coverage.csv) keeps unreadable tokens in place for
alignment. Equal counts alone cannot guarantee that word divisions agree.
Both readings must recognize the same class and agree on the surrounding
glyphs. The test therefore misses cases where one reader omitted a bench
or read a different word. It measures consistency. It cannot establish
which reading is accurate or whether the readers worked independently.

## Checks

The [gate](gate.csv) was committed at 9d48d7e6 before counting actual
disagreements by class. The [pooled margins](margins.csv) reproduced the
pilot hash. Both self-comparisons gave zero mismatches. Reader exchange
preserved the counts. The masking mutation failed as intended. Exhaustive
toy allocations agreed with the exact distribution.

| [Synthetic trials](trials.csv) | Exact call probability | Calls per 200 |
|---|---:|---:|
| Uniform | .03981 | 12 |
| Threefold odds | .91354 | 187 |

The score also checks each group directly from the characters around
the single k or t, sharing the loader and aligned lines with the glyph
method. The two counts agreed. Both stages replayed byte for byte.

## Replay

From the branch root with the cached files and NumPy, run the commands
below. The score verifies the committed gate before counting the split.
Omit `--verify` to regenerate that stage's output.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t941_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t941_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The intentional masking error must fail at the masked context check.

```sh
nice -n 10 python3 -I -B scripts/t941_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=mask
```
