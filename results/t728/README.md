# T728 · GC more often marks three-way divisions as uncertain in B

**Weak cuts** under the [exploratory rule](plan.md). Where GC divides
one ZL word into three, GC marks a larger share of its internal gaps
uncertain than where it divides one word into two. In B the difference
is 14.15 percentage points. Its paired page interval is above zero. Only
B decides. A has a much wider interval that includes zero.

| Section | Three-way | Two-way | All selected lines | Difference, points (95% interval) |
|---|---|---|---|---|
| B | 115/130 (88.46%) | 515/693 (74.31%) | 820/6,923 (11.84%) | +14.15 (+7.05 to +21.32) |
| A | 16/20 (80.00%) | 143/192 (74.48%) | 258/2,395 (10.77%) | +5.52 (−27.08 to +29.21) |

The ending-link difference in B also shrinks when only the three-way
divisions are undone. The paired change is −0.0131 (−0.0213 to −0.0056).
Undoing the other complex divisions alone leaves a positive difference.

| Restored from ZL | B GC minus ZL (95% interval) | A GC minus ZL (95% interval) |
|---|---|---|
| None, T722 baseline | +0.0169 (+0.0084 to +0.0282) | −0.0072 (−0.0357 to +0.0281) |
| Three-way divisions only | +0.0038 (−0.0006 to +0.0107) | −0.0161 (−0.0443 to +0.0179) |
| Other complex divisions only | +0.0160 (+0.0080 to +0.0255) | −0.0032 (−0.0312 to +0.0337) |

![Ending-ratio and uncertainty differences with paired page intervals](t728.svg)

[Every estimate](tables.md) · [Controls](control.md) · [Boundary classes](../t722/README.md)
· [Native GC separators](../t680/README.md)

## Words and IT

Every ZL word type divided three ways occurs once in that section's
[three-way inventory](tables.md#word-inventory). There is no most frequent
type. The only matching IT division is `chey·qy·taiin` in B. Middle dots
in the table show GC divisions regardless of their uncertainty.

| Section | Same as GC | Another split | Intact | Crossing | Different glyphs | Unreadable |
|---|---:|---:|---:|---:|---:|---:|
| B | 1 | 18 | 36 | 2 | 8 | 0 |
| A | 0 | 0 | 6 | 0 | 4 | 0 |

Compare IT at the same locus only when the full readable unspaced sequence
matches ZL. Require both outer boundaries of the ZL word. Crossing means
one or both are missing in IT. Different glyphs refers to the whole line,
so a difference elsewhere on the line can make this comparison unavailable.
GC's conversion used ZL and IT as references.

## What the intervals measure

Keep T722's lines with identical readable ZL and GC glyphs and differing
word counts across the three readings. Start both edits from GC after
T713's two-way rejoins. Between successive shared cuts, replace only
the chosen complex spans with ZL's boundaries. T722's scoring convention
for the f34r.5 drawing gap is unchanged. Recompute T369's ratio R of
excess information between neighboring endings to excess information
within words. Retain the ending categories, ten seeds and within-page
shuffles. Subtract within T722's 2,000 paired page draws.

For uncertainty, use the original GC marks before any rejoin. Pool commas
over commas plus periods, with two internal gaps for each three-way
division. No drawing breaks occurred among these GC separators. All
selected lines contribute to the all-space reference. The [tables](tables.md#gc-separators)
also give that rate on lines containing a three-way division.

Sample the selected pages with replacement using Random(728) reset for
each section. Use the same pages for both rates in each draw, including
all gaps on each sampled page with their multiplicity. Every draw had
both denominators. Both analyses report percentile 95% intervals over
pages, conditional on these readings and sample. A comma signals a
reader's uncertainty. It cannot establish the original spacing or whether
the scribe intended a word division. These comparisons follow T722's
exploratory finding and reuse its pages.

## Verification

Before either comparison, the three T722 reports reproduced byte for byte.
The paragraph comma count matched T680. Restoring both subgroups together
gave T722's complex edit line for line. The [gate](control.md) was committed
before scoring. A fresh process reproduced both tables and controls byte
for byte. Each deliberate error exited nonzero.

| Option | Check |
|---|---|
| `--mutate=edit` | Restore only the chosen spans |
| `--mutate=comma` | Original comma and break handling |
| `--mutate=it` | IT endpoint alignment |
| `--mutate=page` | Pooled rates on repeated pages |
| `--mutate=edge` | Interval endpoint at zero |

Run from the worktree root with T722's cache and NumPy.

```sh
run_gc_thirds() {
  OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t728_thirds.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_gc_thirds --control | diff -u results/t728/control.md -
run_gc_thirds | diff -u results/t728/tables.md -
nice -n 10 python3 -I -B scripts/t728_graph.py
```
