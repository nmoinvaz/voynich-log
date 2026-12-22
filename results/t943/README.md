# T943 · Do long e and i runs occur together on a line?

**Refuted at the tested strength.** Both Currier B readings had slightly
more lines with both runs long than expected, but neither reached its
cutoff. The controls tested doubled conditional odds. Smaller effects
remain possible.

| Reading | Eligible lines | Both long | Expected | Required | Upper p |
|---|---:|---:|---:|---:|---:|
| ZL3b | 1,462 | 311 | 306.03 | 315 | .1798 |
| IT2a | 1,481 | 317 | 315.06 | 324 | .3838 |

For each eligible line, take the farthest pair of nonadjacent interior
words in the same uninterrupted segment, one with an e run and the
other with an i run. Each word contains exactly one run of its assigned
glyph and none of the other glyph. A long run contains at least two
glyphs. Keep the e lengths fixed and exchange the long-i flags among
lines on the same page with the same i word after replacing its run by a
marker. See the [selection and decision rules](plan.md).

## Where the count can change

Most groups have a fixed number of joint long runs. For example, if all
selected e runs in a group are long, every long i run contributes one
match regardless of the exchange. Removing fixed groups shifts the
count and its expectation by the same amount. The [exact upper tails](tails.csv)
are identical. These are two views of the same test.

| Reading | Variable groups / all | Lines in variable groups | Both long | Expected | Fixed contribution |
|---|---:|---:|---:|---:|---:|
| ZL3b | 88 / 794 | 424 | 100 | 95.03 | 211 |
| IT2a | 93 / 823 | 460 | 117 | 115.06 | 200 |

The [scores](score.csv) cover all eligible lines and the variable groups
separately. The [group counts](groups.csv) use the same identifiers as
the [frozen margins](margins.csv). Only the full rows decide the
[result](call.csv).

[T419c](../t419c/t419c.md) compared pages. This test holds page fixed.
It cannot tell whether the two run lengths share a physical cause. Word
position and other context can matter, and groups on a page may depend
on one another.

## Checks

The [gate](gate.csv) was committed at 3154a2b4 before the observed count.
Both hashes agreed with the pilot. The fixtures checked both orders,
tie breaking, line edges, gaps, invalid words, repeated runs and the
exact distribution on small groups. The deliberate nearest-pair error
failed at the farthest-pair check.

| Reading | Exact null call rate | Power at doubled odds | Null calls / 200 | Planted calls / 200 |
|---|---:|---:|---:|---:|
| ZL3b | .04122 | .94824 | 7 | 188 |
| IT2a | .04178 | .94951 | 8 | 187 |

The [synthetic trials](trials.csv) used the conditional count distribution.
The plant weights each allocation by twice the relative weight for each
additional joint long run. A second selector shared the parsed words and
segments, found runs by character pattern and searched from the greatest
distance down. It agreed on both positions and flags for every line.
Both stages replayed byte for byte.

## Replay

From the branch root with NumPy and the cached files, run the commands
below. The score also verifies the gate. Omit `--verify` to regenerate
the corresponding tables.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t943_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t943_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

This intentional error must fail on the farthest-pair toy.

```sh
nice -n 10 python3 -I -B scripts/t943_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=pair
```
