# T937 · Are the last words of circular texts unusually short?

**Refuted at the tested strength.** Short words ended about as many
circular texts as expected under independent rotations in both readings.
Neither reached the threshold of 11 short endings. The controls tested
a fourfold increase in the odds of a short ending. A smaller effect
remains possible.

| Reading | Eligible circles | Short endings | Expected | O/E | Upper p |
|---|---:|---:|---:|---:|---:|
| ZL3b | 40 | 6 | 5.97 | 1.005 | .5669 |
| IT2a | 49 | 7 | 6.54 | 1.070 | .4883 |

The unit is a recorded Cc locus. Short means one or two EVA glyphs under
T409's rule. A rotation preserves all circular neighbors and makes each
word equally likely to be last. A circle with k short words among n
contributes k/n to the expected count. The [decision](call.csv) uses
the exact probability of at least the observed count under the
[registered rule](plan.md).

## Other positions and shared coverage

Only one circle in each reading began with a short word, the same locus
[f57v.2](loci.csv). This is descriptive. The registered test concerned
short endings. No test of a shortage at the first position was registered.

| Reading | Sample | Circles | Short first | Short last | Expected at either slot |
|---|---|---:|---:|---:|---:|
| ZL3b | All eligible | 40 | 1 | 6 | 5.97 |
| IT2a | All eligible | 49 | 1 | 7 | 6.54 |
| ZL3b | Shared | 34 | 1 | 4 | 5.15 |
| IT2a | Shared | 34 | 1 | 5 | 4.56 |

Shared means the same page and numeric locus qualified in both readings.
Each reading keeps its own words and divisions. The [score table](score.csv)
reports the same upper tail throughout. The [exact counts](tails.csv)
include every rotation, even if some give identical text.

## Coverage and limits

The [inventory](coverage.csv) covers T442's numeric folios only. One
nonplain token excludes the whole circle after the minimum size check.
This prevents removal of an unreadable word from moving the endpoint.

| Reading | Cc records | Under five words | Nonplain | Eligible pages | Eligible words |
|---|---:|---:|---:|---:|---:|
| ZL3b | 72 | 1 | 31 | 23 | 1,050 |
| IT2a | 72 | 1 | 22 | 24 | 1,281 |

A transcriber can choose a boundary that differs from the physical
finish. Several circles on a page can share that choice. The null treats
their rotations as independent. The [page table](pages.csv) shows that
f70r2 accounts for two of ZL3b's six short endings. IT2a's seven short
endings occur on separate pages. The test cannot identify where writing
began or ended on the manuscript.

## Controls and replay

The [gate](gate.csv) was committed at c32c9ef3 before scoring. Both
[margins](margins.csv) reproduced the pilot hashes. The gate checks
T442's separators, T409's glyph units, whole-locus rejection and exhaustive
toy rotations with ties and constant cases. A swap of the ends failed as
intended. Convolution of integer rotation counts agreed with the
hypergeometric weights used for the [simulations](trials.csv).

| Reading | Exact size | Power at 4× | Null calls / 200 | Planted calls / 200 |
|---|---:|---:|---:|---:|
| ZL3b | .02470 | .95373 | 5 | 186 |
| IT2a | .04841 | .98487 | 6 | 197 |

The [plant comparison](power.csv) gives the binomial probability of fewer
than 160 detections in 200 trials. At threefold odds, ZL3b had a 32.8%
chance of falling below that gate. The fourfold plant was fixed before
filing. It was the smallest of the three candidates with less than 1%
failure probability in both readings.

From the branch root with the local caches, run the following. The score
also verifies the gate. Omit `--verify` to regenerate each stage's outputs.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t937_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t937_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The deliberate indexing error must stop at the swapped-ends check.

```sh
nice -n 10 python3 -I -B scripts/t937_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=swap
```
