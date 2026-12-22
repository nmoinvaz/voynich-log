# T749 · Readers more often doubt a gap when the joined spelling recurs

**Lexical by the pooled exploratory rule.** Within a page and adjacent
glyph class pair, both readings show higher odds of a doubtful mark when
the joined spelling occurs at least five times on other pages than when
it never occurs there. Requiring each separate piece to appear elsewhere
gives a similar result.

[Plan](plan.md) · [Gate and all synthetic trials](control.md) · [Counts, rates, odds and support](tables.md)

| Sample | ZL3b-n odds ratio (95% page interval) | GC2a odds ratio (95% page interval) |
|---|---:|---:|
| All | 4.59 [3.64, 5.96] | 6.50 [5.31, 8.22] |
| Both pieces attested | 4.82 [3.79, 6.29] | 5.98 [4.80, 7.58] |
| Section A | 4.16 [2.69, 6.96] | 13.32 [7.58, 30.30] |
| Section B | 4.70 [3.59, 6.21] | 5.77 [4.61, 7.32] |
| o before gallows | 4.10 [1.64, 18.99] | 13.61 [5.94, 66.04] |

![Adjusted doubtful mark odds and page intervals for both readings](t749.svg)

## How much evidence contributes?

The crude fractions below cover every gap in the two comparison groups.
The adjusted estimates come from strata with both groups and both mark
states on the same page and glyph pair. The o-before-gallows comparison
has few such pages, explaining its wide intervals.

| Reader | Marks when common | Marks when unseen | Informative strata | Informative pages | Informative pages for o before gallows |
|---|---:|---:|---:|---:|---:|
| ZL | 564/1,124 | 1,390/27,084 | 349 | 127 | 22 |
| GC | 885/1,929 | 858/27,765 | 452 | 126 | 28 |

## What the comparison can establish

The repeated spelling predicts readers' judgments beyond the two coarse
glyph classes and page. A lexical association does not show that readers
consulted a word list. Short fragments, particular forms within a glyph
class and spacing patterns could also predict recurrence. The dictionary
comes from each reading's own divisions. Excluding the focal page prevents
a word there from counting toward its own test, but shared conventions
elsewhere remain. The analysis measures no physical distances or meaning.

[Earlier work](../t745/README.md) found agreement across glyph classes.
[The shared-gap test](../t744/README.md) examined aligned locations.
Here each reader supplies separate gaps and a spelling count from
that same reading. The two estimates should not be treated as independent
replications on different manuscripts.

## Method and checks

Use [T735's eligible gaps](../t735/README.md) and [T745's classes](../t745/plan.md).
For each gap join the two immediately adjacent normalized EVA strings.
Count exact readable tokens on other pages in the reading's paragraph
text, splitting at commas and periods. Omit intermediate counts from
the odds calculation. The reported mean log score includes these gaps.
The deciding comparison follows the issue's count rule. The separate
pieces check addresses the additional condition in the title.

Use Mantel–Haenszel odds ratios over page and glyph pair strata.
The intervals span the central 95% of 2,000 whole-page bootstrap draws,
with spelling counts held fixed. All observed draws had defined ratios.
The other comparisons are descriptive. Only the two pooled intervals
determine the call.

Before measuring observed odds, discard mark locations. Hold the numbers
of common joins and marks fixed within each stratum. Use T744's conditional
distribution to plant odds of 1.5. Recompute the unit-odds expectation
from each copy's margins and check the expected cross-products balance.
Both readers detected the plant in all 20 copies, above the required 16.
The null means repeat because the margins stay fixed.

Enumeration checked the conditional sampling law. The odds matched T680
on the same cells. The first launch stopped at argument parsing because
a transitive import appended a flag. Preserving the original arguments
resolved it. A fresh process reproduced the gate and tables byte for byte.

## Reproduction

From the worktree root with NumPy and T735's data cache run

```sh
run_lexical_gaps() {
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
        nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t749_gaps.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_lexical_gaps --control | diff -u results/t749/control.md -
run_lexical_gaps | diff -u results/t749/tables.md -
nice -n 10 python3 -I -B scripts/t749_graph.py
```

Each deliberate fault failed its intended check.

| Option to `run_lexical_gaps --control` | Check |
|---|---|
| `--mutate=mass` | Conditional probabilities |
| `--mutate=odds` | Known adjusted odds |
| `--mutate=page` | Whole-page bootstrap |
| `--mutate=edge` | Decision thresholds |
| `--mutate=chain` | Gap and drawing exclusions |
| `--mutate=local` | Exclusion of the focal page |
