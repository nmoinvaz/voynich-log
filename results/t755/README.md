# T755 · Older word divisions at doubtful gaps

**Untestable.** Neither older reading passed the power check for
detecting a twofold increase in the odds of joining the pieces.
Descriptively, both joined over half the gaps where ZL and GC placed
commas. They joined about one percent of gaps with two periods.
Very few pages and glyph pairs allow the adjusted comparison.

[Plan](plan.md) · [Alignment by section and all synthetic trials](gate.md) ·
[Descriptive estimates and support](tables.md)

| Reading | Detections | Required | Informative strata | Informative pages |
|---|---:|---:|---:|---:|
| First Study Group (FG2a) | 8/20 | 16/20 | 32 | 26 |
| Currier (CD2a) | 6/20 | 16/20 | 22 | 20 |

![Detection counts and unadjusted join rates at marked and unmarked boundaries](t755.svg)

## What the older readings did

These are descriptive counts. A join means the older reading has no
word cut at the exact glyph offset. The fractions cover every eligible
gap. The Mantel–Haenszel estimate compares within page and glyph pair.

| Reading | Joins at two commas | Joins at two periods | Adjusted odds ratio | 95% page interval |
|---|---:|---:|---:|---:|
| FG2a | 67/118 | 61/5,270 | 79.60 | [22.81, ∞] |
| CD2a | 46/71 | 39/3,490 | ∞ | [∞, ∞] |

The adjusted denominator needs a stratum with both an older cut at a
doubly marked gap and an older join at a doubly plain gap. Just one FG
stratum contributed. In 742 of 2,000 page draws it was absent. No CD
stratum contributed to that denominator. Every CD draw had a positive
numerator and a zero denominator. The infinite estimates reflect this
lack of comparisons and cannot quantify the size of a physical effect.

A comma from ZL alone also coincided with frequent joins. The GC-only
comparison had just two informative pages per reading. For o before
gallows only one FG page and two CD pages contributed. The [tables](tables.md)
give every comparison, including counts of infinite and undefined draws.

## Which lines could be compared?

[The opener study](../t742/t742.md) checked only the initial glyph
class on lines with equal token counts. Here an entire unspaced line
must match. We allow different token counts. Each row uses a different
older reading within the same ZL paragraph frame.

| Reading | ZL loci | Unique older locus | Both readable and drawing-free | Exact with ZL | Also exact with GC | Lines with shared cuts |
|---|---:|---:|---:|---:|---:|---:|
| FG2a | 4,119 | 3,962 | 3,024 | 1,241 | 964 | 951 |
| CD2a | 4,119 | 2,175 | 1,497 | 863 | 675 | 671 |

T742 reads the native units. We apply [T442b's pooled table](../t442/t442b_tables.json)
to every unit and omit lines containing any unmapped token or drawing code.
Each token is parsed into atomic glyphs before concatenation. Match within
the same page and locus only. Use [T744](../t744/README.md) for modern
readings, keeping all exact matches regardless of marks. Require both
modern readings to place a boundary at the tested offset so both can
supply a mark status. All [T745 pairs](../t745/plan.md) are eligible.

The exact matches favor lines with clear glyph readings. The native
tables were fitted using ZL and IT. The files also reflect editorial
choices about loci and paragraph marks. [T748](../t748/README.md)
documented nine earlier shared marks and left the provenance of the rest
open. These comparisons cannot establish whether ZL and GC made
independent judgments or how much space separates the ink on the leaf.

## Checks and uncertainty

The mapping digest, T742 opener counts and T744 selection counts
matched the earlier studies. For the gate retain only the number of
gaps, the number doubly marked and the number of older joins within
each page and glyph pair. Draw synthetic overlap counts at conditional
odds of two. Recompute the exact unit-odds expectation from each copy.
It repeats because the margins stay fixed. A detection requires a lower
page endpoint strictly above one. The gate and alignments were committed
before estimating any observed odds.

Check conditional probabilities by enumeration and odds against T680
using the same counts. Resample whole pages with replacement using
Random(755), keeping all strata on each selected page. Intervals span
the central 95% of 2,000 draws, omitting only undefined ratios. A fresh
process reproduced the gate and descriptive tables byte for byte.

## Reproduction

From the worktree root with NumPy and the T742 and T744 data caches run

```sh
run_old_gaps() {
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
        nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t755_old.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_old_gaps --control | diff -u results/t755/gate.md -
run_old_gaps | diff -u results/t755/tables.md -
nice -n 10 python3 -I -B scripts/t755_graph.py
```

Every deliberate error stopped at its intended check.

| Option to `run_old_gaps` | Check |
|---|---|
| `--mutate=unit` | Combined native gallows |
| `--mutate=cut` | Shared boundaries and exclusive groups |
| `--mutate=plant` | Conditional probabilities |
| `--mutate=page` | Whole-page resampling |
| `--mutate=odds` | Known adjusted odds |
| `--mutate=edge` | Endpoints at one |
| `--mutate=freeze` | Frozen gate |
