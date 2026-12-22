# T833 · Do adjacent lines disagree together?

[Issue 436](https://github.com/nmoinvaz/voynich-log/issues/436) · [Plan](plan.md) ·
[All results](score.csv) · [Shuffled counts](draws.csv)

**Refuted at the gated size.** We counted about 16 more adjacent pairs
with disagreements on both lines than the shuffle predicted.
The one-sided p-value was .1337. The test did not detect clustering under
the registered rule. Weaker clustering remains possible.

| Scope | Lines | Lines differing | Mobile lines | Adjacent pairs | Both differ | Shuffle mean | Excess | One-sided p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pooled | 4,118 | 1,661 | 3,445 | 3,911 | 711 | 695.32 | +15.68 | .1337 |
| A | 1,557 | 603 | 1,198 | 1,443 | 263 | 252.44 | +10.56 | .0898 |
| B | 2,466 | 1,005 | 2,177 | 2,383 | 419 | 415.17 | +3.83 | .3851 |

Pooled decides. It includes 95 lines outside A and B. The section rows are
descriptive. T832 [flagged no nominal IDs](source.csv), so removing pairs
touching flagged IDs left all three comparisons unchanged.

## What the test measures

A line differs if its complete native glyph streams disagree after spaces
are removed. Use numbered P lines matched by page and number, as in T798.
Count only consecutive P lines on the same page, in that order in both files.
Keep the original adjacency lists so an omitted line cannot create a new pair.

Shuffle the binary indicators within each [page and length bin](bins.csv),
using ZL lengths 1–10, 11–20 and so on. Mobile lines have both indicator
values in their stratum. Fixed strata remain in the count. In 9,999 draws,
1,336 reached or exceeded 711, including 144 ties. Add one to the numerator
and denominator. The exact conditional mean is 695.12. For endpoints in
different strata multiply their disagreement fractions. Within one stratum
with k disagreements in n lines, use k(k−1) / [n(n−1)].

The result cannot identify which reader is right or explain the differences.
Shared editorial decisions could affect both readings.

## Gate and checks

| Control | Calls | Requirement |
|---|---:|---:|
| Independent normal ranks | 8/100 | At most 10 |
| Correlated normal ranks | 100/100 | At least 80 |

The [controls](trials.csv) used only the line order, bins and disagreement
totals. Assign the fixed count of flags to the highest synthetic scores within
each stratum. The plant uses stationary normal scores with correlation .35
between neighbors, restarting at each break in adjacency. This correlation
applies to latent scores. The binary flags can have a different correlation.
Each trial used 999 shuffles. The [gate](gate.csv) and [toy](toy.csv) were
committed at `99278101` before the observed count.

The T798 [anchors](anchors.csv) matched. The toy exhausts 60 assignments
and tests a missing line, a page break and ties. The intentional bridge
mutation failed. A separate check intersected the two files' original
edge sets from T442 and recovered all observed counts. It also recounted
the tails from the saved draws. All generated tables replayed byte for byte.

## Reproduction

From the worktree root with NumPy installed, use T832's committed flag file.
If running the unmerged branches, set FLAGS to
`../t832-line-ids/results/t832/flags.csv` instead.

```sh
DATA="$HOME/Source/voynich-log/dl"
FLAGS=results/t832/flags.csv
if [ ! -f "$FLAGS" ]; then FLAGS=../t832-line-ids/results/t832/flags.csv; fi
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t833_gate.py "$DATA" --verify
nice -n 10 python3 -I -B scripts/t833_score.py "$DATA" "$FLAGS" --verify
```

Omit `--verify` to write the tables. Replace it with `--mutate=bridge` on
the gate command for the intentional failure.
