# T861 · Neighboring ring labels and their final glyphs

[Issue 464](https://github.com/nmoinvaz/voynich-log/issues/464) · [Plan](plan.md) ·
[Results](score.csv) · [Rings](rings.csv) · [Eligible edges](edges.csv)

**Refuted at the gated strength.** Neighboring labels shared their final
glyph only slightly more often than expected from each ring's mix of
endings. The test did not detect an excess. The controls tested strong
grouping on half the rings. A weaker effect remains possible.

| Eligible edges | Matches | Expected | Observed / expected | Upper-tail p |
|---:|---:|---:|---:|---:|
| 347 | 108 | 105.550 | 1.023 | .3692 |

## Measurement

The [ring inventory](inventory.csv) matched T527 by page, type, size
and unreadable count. T542 and T527 gave the same locus IDs. Use the
final EVA glyph of the last word of each readable label. Sort labels by
increasing clock angle with ties by numeric locus number. Include the
closing edge. Drop each edge touching an unreadable label, leaving the
missing position in place. No starting angle is required.

| Inventory | Count |
|---|---:|
| Clocked rings | 32 |
| Label positions | 363 |
| Unreadable positions | 8 |
| Edges removed | 16 |

Hold the [readable positions](slots.csv) and [final counts](margins.csv)
fixed in each ring. For m readable labels the probability of matching at
an eligible edge is the sum of c(c−1) over final-glyph counts c, divided
by m(m−1). Multiply by the eligible edge count and sum across rings.
The pooled upper tail includes ties, with one added to both counts.

| Permutations | At least observed | Ties | Mean |
|---:|---:|---:|---:|
| 9,999 | 3,691 | 601 | 105.529 |

The [draws](draws.csv) exchange readable labels independently within
each ring. The result tests local arrangement only. It does not establish
a writing sequence or the meaning of any label.

## Checks

The [gate](gate.csv) was committed at `80ad98cd` before observing neighbor
matches. The [controls](trials.csv) used only final counts and geometry.
Negatives shuffled every ring. Each plant grouped equal endings into
blocks on half the rings chosen afresh, with random block order and cyclic
shift. The other rings were shuffled. Each trial used 999 null draws.

| Control | Calls | Requirement |
|---|---:|---:|
| Uniform | 2/100 | At most 10 |
| Grouped endings | 100/100 | At least 80 |

The [toy](toy.csv) exhausts a tied case and checks clock ties, rotation,
reversal and missing positions. A deliberate omission of the closing edge
failed. A separate check rebuilt the edges using clock minutes and
enumerated all ordered pairs of readable labels for the expected count.
It shares T527's extraction and cleaning. Every edge, expectation and tail
agreed. All tables replayed byte for byte.

## Reproduction

From the worktree root with the project dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t861_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t861_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t861_check.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Omit `--verify` to regenerate. Replace it with `--mutate=wrap` on the
gate command for the intentional failure.
