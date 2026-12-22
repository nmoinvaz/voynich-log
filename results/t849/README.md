# T849 · Similar line fill persists away from marked drawings

[Issue 452](https://github.com/nmoinvaz/voynich-log/issues/452) · [Plan](plan.md) ·
[Scores](score.csv) · [Intervals](intervals.csv) · [Page draws](bootstrap.csv)

**Supported.** In both readings, adjacent interior lines of clear paragraphs
differed by about 22–23% fewer glyphs than a random ordering of the same
lines predicted. Text-only panels alone showed about a 21% reduction.
The pattern was stronger relative to the local baseline beside marked
drawings. Both contrast intervals are above zero.

| Reading | Clear reduction | 95% interval | Drawing reduction | Drawing minus clear | 95% interval for difference |
|---|---:|---:|---:|---:|---:|
| ZL3b | 23.23% | 15.92–29.83% | 39.47% | +16.24 points | +6.40 to +25.59 |
| IT2a | 21.65% | 14.25–28.09% | 40.38% | +18.74 points | +8.14 to +28.46 |

The raw differences are larger beside marked drawings. The random-order
expectation grows even more. This distinction matters when interpreting
the larger relative reduction. The evidence rules out confinement to marked
drawing paragraphs under the registered rule. It cannot establish a writing
habit. Page type and interruption marks approximate the available space.
No image measurements enter the comparison. The two readings describe
the same manuscript.

## What was compared

| Reading | Paragraph group | Pages | Paragraphs | Pairs | Observed S | Expected E | Reduction | p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | Clear | 23 | 47 | 341 | 2.692 | 3.507 | 23.23% | .0001 |
| ZL3b | Drawing | 79 | 90 | 520 | 3.231 | 5.338 | 39.47% | .0001 |
| ZL3b | Text only | 6 | 19 | 125 | 2.880 | 3.652 | 21.14% | .0001 |
| ZL3b | Recipes | 17 | 28 | 216 | 2.583 | 3.423 | 24.52% | .0001 |
| IT2a | Clear | 23 | 48 | 339 | 2.770 | 3.535 | 21.65% | .0001 |
| IT2a | Drawing | 75 | 85 | 458 | 3.288 | 5.516 | 40.38% | .0001 |
| IT2a | Text only | 6 | 19 | 124 | 2.847 | 3.608 | 21.10% | .0001 |
| IT2a | Recipes | 17 | 29 | 215 | 2.726 | 3.493 | 21.97% | .0001 |

Use [T846's frozen paragraphs](../t846/inventory.csv) and
[panel map](../t846/panels.csv). Clear includes text and recipe paragraphs
without any literal drawing interruption. Drawing requires a mark anywhere
in a paragraph on an H, B, P or C panel. Text and recipes are descriptive
subsets of clear. The split follows T841's known pooled result and is
exploratory. T846 stopped before any group outcome.

S is the mean absolute difference in glyph count across adjacent interior
pairs. E averages all unordered differences in each paragraph, weighting
by its number of adjacent pairs. R = 1 − S/E. In each row none of the
[9,999 permutations](draws.csv) equaled or beat the observed sum in the
lower tail. The plus-one correction gives the smallest possible p.
Intervals use the 2.5th and 97.5th percentiles of 2,000 independent
whole-page draws within groups. Each draw recomputes both means.

## Calibration and controls

T846's plants averaged near the 10% decision threshold. The revised
calibration targeted twice that threshold using only sorted totals.
The first grid point reaching 20% was fixed for each sample across 500
synthetic orders sharing innovations over the [grid](grid.csv).

| Reading | Group | Previous rho | Mean R | Chosen rho | Mean R | Plant calls | Negative calls |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | Clear | .62 | .19846 | .63 | .20200 | 100/100 | 0/100 |
| ZL3b | Drawing | .67 | .19815 | .68 | .20116 | 100/100 | 0/100 |
| IT2a | Clear | .63 | .19907 | .64 | .20275 | 100/100 | 0/100 |
| IT2a | Drawing | .68 | .19968 | .69 | .20263 | 100/100 | 0/100 |

Rho controls the synthetic normal ranks. The [choices](choices.csv) were
committed at `ef7c67f1` before the independent [gate](gate.csv). Every
cell passed with fresh [trials](trials.csv). Both gate and persistence
require p ≤ .05 and R ≥ .10. The gate was committed at `a91f102f`
before scoring. The rank implementation agreed with T841 on synthetic
data. T846's fixtures passed and deliberate rank and bootstrap errors
failed. Every table replayed byte for byte. A separate check recombined
T841's archived sums using the same frozen group labels and bootstrap
indices. All reductions and page draws matched.

## Reproduction

From the worktree root with the project dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t849_calibrate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t849_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t849_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t849_check.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Omit `--verify` to regenerate. For intentional failures replace it with
`--mutate=rank` in calibration or `--mutate=page` in the gate.
