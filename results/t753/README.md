# T753 · Word length and a third reader’s word list

**Untestable overall.** Using IT2a’s word list preserves the association
between recurring joined spellings and doubtful spaces in both readings.
The controls lacked power to tell whether word length explains it.
The two comparisons that matched lengths stopped before observed odds.

[Plan](plan.md) · [Controls and all trials](gate.md) · [Counts and estimates](tables.md)

## What changing the word list shows

Compare gaps whose joined spelling appears at least five times on
other pages against gaps whose joined spelling never appears there.
Hold the page and neighboring glyph classes fixed. The estimates are
Mantel–Haenszel odds ratios for a doubtful mark. Brackets give central
95% intervals from 2,000 whole-page bootstrap draws.

| Word list | ZL | GC2a |
|---|---:|---:|
| Focal reading in [T749](../t749/tables.md) | 4.59 [3.64, 5.96] | 6.50 [5.31, 8.22] |
| IT2a in T753 | 4.65 [3.69, 6.01] | 6.43 [5.19, 8.16] |
| IT2a with both pieces separately attested | 5.01 [3.95, 6.45] | 6.15 [4.94, 7.85] |

![Recovery of planted odds and comparison of off-page dictionaries](t753.svg)

The result needs no word list supplied by the reader who flagged the
gap. It may still reflect common reading conventions, physical spacing
or length. All readings concern the same manuscript. The comparison
does not measure ink or establish a reason for the marks.

The IT2a word list uses readable paragraph tokens, excluding the focal
page by identifier. No line alignment with IT2a is required. Membership
in the common and unseen groups can change with the list. The intervals
describe each estimate separately. They do not test equality of the
estimates. The [full tables](tables.md) include both sections and the
sparser o-before-gallows comparison.

## Why the length question remains open

Each gate required detection in at least 16 of 20 copies for each
reader at planted odds of 1.5. An informative stratum has both common
and unseen joins and both marked and unmarked gaps. Many strata lose
one of these comparisons after separating lengths.

| Variant | ZL informative strata | GC informative strata | ZL detections | GC detections |
|---|---:|---:|---:|---:|
| [T749 baseline](../t749/control.md) | 349 | 452 | 20 | 20 |
| Length | 85 | 126 | 9 | 11 |
| IT2a list | 355 | 451 | 19 | 20 |
| Both changes | 89 | 137 | 8 | 11 |

The length strata use the sum and minimum of the two atomic glyph
counts, measured before joining. This preserves each piece’s glyphs
at the cut. Word lookup uses the concatenated EVA spelling. The
synthetic controls preserve the comparison counts and total marks in
each stratum. Each copy recomputes the exact null at unit odds.

## Checks and reproduction

Collapsing the length strata reproduced the original T749 margins for
each dictionary. Replacing only the dictionary inside T749 reproduced
every pooled IT2a cell. These checks share the T749 loaders and odds
code. The first scoring attempt stopped because a margin check compared
tuples with lists. Converting both to lists retained the exact check.
The gate and estimates reproduced byte for byte in fresh processes.

From the worktree root with T749 inputs and NumPy run

```sh
run_gap_lengths() {
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
        nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t753_gaps.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_gap_lengths gate | diff -u results/t753/gate.md -
run_gap_lengths score | diff -u results/t753/tables.md -
nice -n 10 python3 -I -B scripts/t753_graph.py
```

Each deliberate fault stopped at its intended check.

| Argument to `run_gap_lengths score` | Check |
|---|---|
| `--mutate=length` | Atomic lengths and bin edges |
| `--mutate=source` | Third reading |
| `--mutate=tie` | Interval touching one |
| `--mutate=local` | Page exclusion |
| `--mutate=page` | Whole-page resampling |
| `--mutate=mass` | Conditional distribution |
| `--mutate=gate` | Frozen control |
