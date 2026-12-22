# T841 · Adjacent interior lines have similar glyph totals

[Issue 444](https://github.com/nmoinvaz/voynich-log/issues/444) · [Plan](plan.md) ·
[Scores](score.csv) · [Paragraphs](paragraphs.csv) · [Draws](draws.csv)

**Supported.** The mean absolute difference in glyph count between adjacent
interior lines was about one third smaller than expected in a random ordering
of those same lines. Neither reading had a shuffle as low as the observation.
Only the pooled rows decide. The A and B rows show the direction in each
section.

| Reading | Scope | Paragraphs | Pairs | Mean difference | Exact null mean | Reduction | Lower-tail p |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | Pooled | 258 | 1,628 | 2.916 | 4.411 | 33.89% | .0001 |
| IT2a | Pooled | 258 | 1,588 | 2.936 | 4.455 | 34.10% | .0001 |
| ZL3b | A | 123 | 740 | 3.054 | 4.785 | 36.17% | .0001 |
| ZL3b | B | 135 | 888 | 2.802 | 4.100 | 31.66% | .0001 |
| IT2a | A | 121 | 710 | 3.032 | 4.778 | 36.54% | .0001 |
| IT2a | B | 137 | 878 | 2.858 | 4.194 | 31.86% | .0001 |

These counts measure local variation in line fill. Glyph counts approximate
physical width. A gradual change in space beside a drawing or a change in
writing habits could produce this result. The test cannot distinguish those
mechanisms. Both readings describe the same manuscript.

## Measurement

Use the A/B page map from ZL3b, with explicit paragraph marks from each
reading separately. Split at a page change, a start mark or a previous
end mark, using T794's explicit mode. Remove first and last lines, keep
at least four nonempty interior P lines and reject the entire paragraph
if any interior line is empty. Count T832 glyphs ignoring spaces. The
readings have different paragraph memberships despite the equal pooled
paragraph counts.

For a paragraph of n interior lines, each unordered pair becomes adjacent
with probability 2/n under permutation. Multiply the sum of all pairwise
absolute differences by 2/n, sum across paragraphs and divide by the
total number of adjacent pairs. This gives the exact null mean. The
reduction uses that mean. The one-sided p-value adds one to the number
of shuffles at or below the observed sum and divides by 10,000 including
the observation. The reported p is the smallest possible with these draws.

## Controls and verification

The [inventory check](inventory-check.md) first stopped on extra fRos keys
outside the sample. Both loaders agreed on all A/B P identifiers in order.
The [gate](gate.csv) used [sorted interiors](inventory.csv) only and was
committed at `a154f0c4` before measuring the original sequence.

| Reading | Short paragraphs omitted | Empty interiors omitted | Calls on negatives | Calls on plants |
|---|---:|---:|---:|---:|
| ZL3b | 452 | 0 | 4/100 | 100/100 |
| IT2a | 486 | 0 | 3/100 | 100/100 |

The [controls](trials.csv) assigned the sorted lengths to ranks of normal
scores generated independently for each paragraph. Lag correlation was
zero for negatives and .35 for plants. This parameter describes the
synthetic scores. Each trial used 999 permutations. Both readings met
the gate of at most 10 false calls and at least 80 detections.

The [toy](toy.csv) exhausts tied orders and checks the exact mean, reversal,
breaks and ties. An intentional bridge failed. A second implementation
using the same T442 tokens and T832 glyphs reconstructed the paragraphs
directly from marks, enumerated every unordered pair for the expectation
and recounted the tails from the draws. All tables replayed byte for byte.

## Reproduction

From this worktree's root, use Python with NumPy and the project dependencies.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t841_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t841_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t841_check.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Omit `--verify` to regenerate. Replace it with `--mutate=bridge` on the
gate command for the intentional failure.
