# T709 · The GC ending link is stronger on lines with different word counts

**Spacing-dependent under the exploratory rule.** In A, both paired intervals
include zero where all three counts agree. Where counts differ, only GC2a
has an interval above zero against ZL. IT2a's interval still includes zero.
Section B shows the same pattern and does not enter the decision.

| Section | Counts | IT2a − ZL (95% interval) | GC2a − ZL (95% interval) |
|---|---|---|---|
| A | Agree | −0.0008 (−0.0208 to +0.0189) | +0.0108 (−0.0090 to +0.0315) |
| A | Differ | −0.0180 (−0.0425 to +0.0160) | +0.0403 (+0.0212 to +0.0787) |
| B | Agree | +0.0001 (−0.0060 to +0.0055) | +0.0031 (−0.0032 to +0.0093) |
| B | Differ | −0.0055 (−0.0154 to +0.0019) | +0.0241 (+0.0157 to +0.0354) |

![Paired differences in the ending link by word-count agreement](t709.svg)

[Plan](plan.md) · [Every reading and page interval](tables.md#paired-page-estimates)
· [T646's two-reader analysis](../t646/exploratory.md) · [Transcription sources](../t442/sources.md)

## What this establishes

T646's earlier split motivated this test. A paired interval excluding zero in one
group and including it in another does **not** directly test the difference between
groups. Word-count changes can accompany glyph differences. Equal counts can hide
different boundaries. The result isolates a pattern in GC's reading, without proving
that spaces alone caused the difference. The readings share pages and the pooled
GC conversion used ZL and IT as references.

## Alignment and boundaries

T653 aligns paragraph lines by page and line number. Unreadable tokens keep their
slots when defining agreement. T369 calculates R on its own readable words, so
the number of usable lines can differ slightly by reading. Counting readable words
alone as in T646 would reassign lines in both directions.

| Section | Counts agree | Counts differ | Missing | Agree to differ | Differ to agree |
|---|---:|---:|---:|---:|---:|
| A | 850 | 707 | 0 | 158 | 31 |
| B | 1,110 | 1,356 | 1 | 145 | 39 |

On lines with differing counts, compare boundaries only when a pair of readings
has a fully readable identical glyph sequence. In the direction from ZL to GC,
one ZL word often becomes two. IT more often merges ZL words.

| Section | Pair | Matching glyph lines | Splits | Merges | Complex |
|---|---|---:|---:|---:|---:|
| A | ZL to GC | 367 | 192 | 102 | 20 |
| A | ZL to IT | 395 | 75 | 186 | 19 |
| B | ZL to GC | 719 | 693 | 62 | 69 |
| B | ZL to IT | 764 | 155 | 285 | 18 |

These are counts of events between consecutive shared boundaries. A line can have
several events or none. When GC splits a ZL word, the first part most often ends
in o in A and l in B. The second part most often ends in y in both. See
[all pair counts](tables.md#differing-lines-by-reading-pair) and the
[full glyph counts](tables.md#final-glyphs-of-split-parts). Internal marks the
end of the first part. Last marks the shared end. On mergers these refer to
the parts in the first reading. Native token boundaries include drawing gaps.

## Measurement and checks

The original T369 function removes identical or one-edit neighboring words.
It measures excess mutual information between the remaining neighboring endings,
divided by excess information between the parts within words. Each excess subtracts
the mean over within-page partner shuffles. Use T646's common word division fitted
on the three full readings per section, and average ratios over its ten seeds.
The [historical natural ranges](tables.md#frozen-t369-natural-ranges) are unchanged
from the [original full-section layout](../t646/zl/t369.out). They are context only.

For every class and section the three readings use the same 2,000 whole-page
draws with replacement. Each page carries its realized partner permutations when
resampled. Page multiplicities weight the joint counts. The marginal terms cancel
within each observed-minus-shuffled calculation. Recompute each ratio on pooled
counts, average over seeds and subtract readings within draws. The 95% percentile
intervals describe page sampling conditional on the fixed conversion, word division
and permutations. They do not cover editorial uncertainty.

All eight two-reader split ratios reproduced at T646 precision, as did both sample
sizes and T653's inventory. The weighted calculation agreed with the original
excesses and ratios at unit weights for every seed. On a repeated-page fixture it
agreed with direct counting. A preliminary inventory print reversed the headings
for equal and differing counts. The underlying comparison checked the correct
counts. The headings were corrected before the page analysis.

Run from the worktree root with T646's local data and NumPy. A fresh process
reproduced the tables byte for byte. Each deliberate error exited nonzero.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t709_spaces.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t709/tables.md -
nice -n 10 python3 -I -B scripts/t709_graph.py
```

| Option | Check |
|---|---|
| `--mutate=weights` | Repeated-page information calculation |
| `--mutate=position` | T653 alignment |
| `--mutate=boundary` | Split and merge example |
| `--mutate=decision` | Paired interval rule |
| `--mutate=prior` | T646 two-reader result |
