# T850 · Similar line fill reaches two lines away

[Issue 453](https://github.com/nmoinvaz/voynich-log/issues/453) · [Plan](plan.md) ·
[Scores](score.csv) · [Pairs](pairs.csv) · [Permutation sums](draws.csv)

**Supported.** After removing every other interior line, the remaining
neighbors differed by about a quarter fewer glyphs than a random order
predicted. No adjacent manuscript lines enter the comparison. The effect
survives in both readings of the same manuscript.

| Reading | First retained interior | Pages | Paragraphs | Pairs | S | E | Reduction | p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| IT2a | 1 | 12 | 18 | 112 | 2.911 | 3.832 | 24.05% | .0001 |
| ZL3b | 1 | 12 | 18 | 114 | 2.816 | 3.802 | 25.93% | .0001 |
| IT2a | 2 | 12 | 17 | 100 | 2.930 | 3.591 | 18.40% | .0001 |
| ZL3b | 2 | 12 | 18 | 108 | 2.880 | 3.523 | 18.27% | .0001 |

The first two rows decide. The opposite parity is descriptive. The
sample covers only T849 clear paragraphs long enough for the test.
The clear designation comes from markup and page types. A stationary
process with independence beyond one line would leave exchangeable
observations after thinning. Both slow variation in available space
and a writing habit passed recursively down the page can yield dependence
beyond one line. The result cannot identify a cause.

## Measurement

Use the [frozen positions](samples.csv) within T849's clear paragraphs.
Parity zero begins at the first interior line, the second line of the
paragraph. Retain every other line and require at least four retained
totals per paragraph. Each parity applies the minimum separately.

S is the pooled mean absolute glyph-count difference between successive
retained lines. E weights the mean over all unordered pairs within each
retained paragraph by its number of successive pairs. Reduction is
1 − S/E. The decision required at least 10% and a lower-tail p at most
.05 in each reading. All 9,999 permutations within the retained samples
had larger sums. Counting ties and adding one to the numerator and
denominator gives the minimum attainable p.

## Controls

[Gate](gate.csv) and samples committed at `b384ed2c` before measuring
any lag-two pair. [Synthetic trials](trials.csv) used only sorted full
interior totals. Assign ranks in the complete paragraph, thin and
recompute the expected value and permutation distribution for the retained
sample in each trial. The two negatives use independent normal innovations
or the sum of two successive innovations. The slow plant adds a linear
trend of three standard deviations with a random sign per paragraph.

| Reading | Independent calls | One-step calls | Slow detections |
|---|---:|---:|---:|
| IT2a | 2/100 | 0/100 | 99/100 |
| ZL3b | 4/100 | 0/100 | 100/100 |

Both negatives stayed within the limit of ten calls. Both plant results
exceeded the required eighty detections. The [toy](toy.csv) checked all
tied orders, reversal and paragraph boundaries. The deliberate off-by-one
error failed. A separate check rebuilt the paragraphs from the source
using T841's verification reader, checked every retained pair and
enumerated the exact expectations directly. It shares the glyph parser
and the T846 clear labels. All tables replayed byte for byte.

## Reproduction

From the worktree root with the project dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t850_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t850_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t850_check.py "$REPO" "$DATA/bible" scripts "$DATA"
```

The gate and score use frozen archives. The check reads the original
files. Omit `--verify` to regenerate. Replace it with `--mutate=parity`
on the gate command for the intentional failure.
