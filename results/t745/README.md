# T745 · Readers agree on which glyph pairs surround doubtful gaps

**Glyph-driven by the pooled exploratory rule.** The two readings rank
glyph pairs more similarly than expected from [line-level clustering](../t735/README.md).
No within-line shuffle matched the observed correlation. Sections A and B
show the same pattern. The pooled sample also includes other sections.

[Plan](plan.md) · [Gate](control.md) · [Five highest and lowest rates per reader](tables.md#highest-and-lowest-eligible-rates) · [All pair counts](tables.md#all-pairs)

| Sample | Pairs | Spearman | Shuffle mean | Middle 95% of shuffles | Upper p |
|---|---:|---:|---:|---|---:|
| All | 56 | .927 | .446 | [.229, .643] | .000100 |
| A | 42 | .874 | .363 | [.089, .616] | .000100 |
| B | 50 | .900 | .354 | [.093, .588] | .000100 |

![Doubtful gap rates by adjacent glyphs and comparison with within-line shuffles](t745.svg)

## Where readers hesitate

Even when a gallows starts the next piece, the rate depends strongly on
the preceding glyph. Both readers often mark a doubtful gap after **o** in
this setting and hardly ever after **n**. The high rate between **o** and
**a** comes from fewer gaps. Counts below give marks over eligible gaps.

| Left glyph | Right glyph | ZL | GC2a |
|---|---|---:|---:|
| o | gallows | 98/219 | 141/299 |
| y | gallows | 175/1,250 | 120/1,234 |
| n | gallows | 0/256 | 1/262 |
| o | a | 26/47 | 48/89 |
| n | q | 0/384 | 0/379 |

These are rates by class. Readers may mark different physical gaps, and
the readings may share conventions. The test cannot separate the influence
of a single neighboring glyph from an interaction of the two. It measures
neither stroke direction nor physical distance on the page.

## Comparison and checks

Keep each reading's own eligible T735 gaps. Mark a native comma as
doubtful and a period as clear. The line totals, gap flags and published
inventories matched T735. Use each pair with at least 30 gaps in both
readings, giving equal weight to each pair and average ranks to ties.
An independent midrank calculation on exact fractions reproduced each
observed correlation using the same counts.

Exchange marks among all eligible gaps on each line, including rare
pairs, independently by reader. This preserves the mark total on each
line. Shared line effects can therefore produce positive correlations
even under exchange. The ranges describe the conditional distribution
over 10,000 shuffles. They do not estimate uncertainty across manuscripts.
The upper tail counts ties and adds one to numerator and denominator.

Before measuring observed rates, replace all flags with independent
draws under a fixed checkerboard of high and low probabilities. High
probabilities are twice the low ones, with the expected mark total fixed
per reader. All 20 copies passed the same test, exceeding the required
16. The initial launch stopped at argument parsing. Supplying T735's
four paths resolved it. A fresh process reproduced the gate and tables
byte for byte.

## Reproduction

From the worktree root with NumPy and T735's data cache run

```sh
run_gap_pairs() {
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
        nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t745_gaps.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_gap_pairs --control | diff -u results/t745/control.md -
run_gap_pairs | diff -u results/t745/tables.md -
nice -n 10 python3 -I -B scripts/t745_graph.py
```

Each deliberate fault stopped at the intended check.

| Option to `run_gap_pairs --control` | Check |
|---|---|
| `--mutate=gap` | Glyph classification and gap inventory |
| `--mutate=rank` | Tied ranks |
| `--mutate=line` | Preserved line totals |
| `--mutate=tail` | Inclusive upper tail |
| `--mutate=edge` | Strict decision threshold |
