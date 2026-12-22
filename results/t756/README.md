# T756 · Older divisions and length matching within sections

**The older-reader test is untestable.** Neither reading recovered
enough planted differences after pooling pages within a section.
The separate length check passed for both modern readings. Recurring
joined spellings still had higher odds of a doubtful mark after
matching on the two length bins, section and neighboring glyph classes.

[Plan](plan.md) · [Synthetic controls](gate.md) · [All estimates and contributions](tables.md)

| Comparison | Reading | Detections | Required | Adjusted odds ratio | 95% page interval |
|---|---|---:|---:|---:|---:|
| Older joins, descriptive | First Study Group | 12/20 | 16/20 | 42.18 | 19.64–146.32 |
| Older joins, descriptive | Currier | 4/20 | 16/20 | 86.40 | 33.97–499.27 |
| Doubtful marks with lengths matched | ZL | 20/20 | 16/20 | 1.85 | 1.49–2.37 |
| Doubtful marks with lengths matched | GC2a | 18/20 | 16/20 | 2.30 | 1.87–2.86 |

![Separate scales for the two comparisons with their control detections](t756.svg)

## Older joins

The [T755 alignment](../t755/README.md) and raw counts are unchanged.
Compare older joins at boundaries flagged by both modern readers against
joins at boundaries both left unmarked. The earlier page-based test
had just one stratum contributing to the First Study Group denominator
and none for Currier. Pooling pages gives more such strata, but power
to detect a twofold increase remains low. Five Currier bootstrap draws
still gave infinite estimates. The descriptive estimates cannot
establish ambiguity on the page.

| Reading | Joins at two commas | Joins at two periods | Strata contributing to denominator |
|---|---:|---:|---:|
| FG2a | 67/118 | 61/5,270 | 11 |
| CD2a | 46/71 | 39/3,490 | 6 |

## Word lengths

Use [T753’s length comparison](../t753/plan.md) with each reading’s
own dictionary. Compare joined spellings seen at least five times
on other pages with those never seen there. Match on the combined
glyph length and the shorter piece’s length in the original bins.
Both readers passed the gate at planted odds of 1.5.

The estimates are smaller than [T749’s](../t749/README.md).
Both the length adjustment and the switch from page to section
changed. These results cannot isolate how much of the difference
is due to length. The bins allow differences within each range,
and reading conventions can affect the dictionary.

## Method and checks

Exploratory. The older raw counts were already known. Pool by ZL
section A, B or Other and T745 glyph pair, adding both length bins
for the second comparison. Before scoring, discard outcome positions.
In each stratum draw the exposed outcome total from the conditional
odds distribution. Place outcomes uniformly among exposed and
reference slots separately. Slots stay on their pages. This preserves
stratum totals and allows outcome counts to vary across pages.

Intervals are central percentiles from 2,000 whole-page draws.
Rebuild the section tables with each page’s multiplicity before
computing the Mantel–Haenszel odds ratio. Resampling pages keeps
observations from the same page together. The estimator can still
reflect differences between pages within a section.

Check both earlier inventories. Compare the matrix calculation with
literal resampling and T680 cross-products on selected draws. These
calculations share the page weights. Synthetic fixtures also cover
unmatched pages, empty cells and stratum assignment. The control and
estimate tables reproduced exactly in a fresh process.

## Reproduction

From the worktree root with the earlier inputs and NumPy run

```sh
run_gap_sections() {
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
        nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t756_section.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_gap_sections gate | diff -u results/t756/gate.md -
run_gap_sections score | diff -u results/t756/tables.md -
nice -n 10 python3 -I -B scripts/t756_graph.py
```

All six intentional errors stopped the run.

| Argument to `run_gap_sections score` | Check |
|---|---|
| `--mutate=section` | Pooling across pages |
| `--mutate=page` | Page multiplicity |
| `--mutate=plant` | Conditional probabilities |
| `--mutate=unit` | Historical glyph conversion |
| `--mutate=local` | Off-page counts |
| `--mutate=gate` | Frozen control |
