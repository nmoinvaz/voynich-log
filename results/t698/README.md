# T698 · The opening-pair comparison holds in four manuscripts

**Holds under the registered rule.** Four manuscripts passed at the weaker
target. None had an excess pair called by T665 after correction for multiple
tests. All four are Middle Dutch. The comparison has little to say about
the six manuscripts set aside.

| Text | Eligible | Powered at 1.33× | Observed O/E ≥ 1.33 | Of those, powered | BH excesses |
|---|---:|---:|---:|---:|---:|
| H1 | 132 | 36 | 2 | 0 | 0 |
| H7 | 132 | 30 | 2 | 0 | 0 |
| H12 | 132 | 26 | 4 | 0 | 0 |
| H13 | 132 | 34 | 2 | 0 | 0 |

The cross-check matters. Ten observed pairs reached the size threshold.
**Every one fell outside the pairs with adequate power.** A large ratio
on a pair with a small expected count can be noisy. These data cannot
exclude small effects there. The [comparison table](tables.md#comparison)
lists the pairs and their raw p-values. The tables above it put each
target probability beside the original observation and BH result.

The weaker list was committed at `927e5737` before joining the T665
observations. The earlier aggregate result was known and the layout of
T665's F1 table was inspected while planning. No new observed pair counts
or BH decisions were computed.

![Power to recover one planted opening pair at a time](t698.svg)

## How to read the power test

Each text keeps its own opening classes and first, second and final lines
of each block. Each trial plants one directed pair in the exchangeable
middle lines by conditioning on its total count, rounded half up. All other
pairs enter the same Benjamini–Hochberg calculation. [Per-text gate tables](gate.md)
give each planted pair's expected count, target, maximum, raw two-sided p
and number of detections. The raw p for the given target is fixed. Other
pairs can change its rank and therefore the multiple-testing decision.

The [plan](plan.md) keeps the ten passing texts from [T665](../t665/t665.md).
Their previous clean-shuffle controls stand. The ZL3b check uses T658's
classes and blocks separately. A manuscript needs at least 16 pairs detected
in at least 16 of 20 trials each. The five weaker ZL patterns named on
the issue all pass the new gate individually.

| ZL pair | Detections in 20 single-pair trials |
|---|---:|
| y→o | 20 |
| y→d | 20 |
| o→q | 20 |
| d→q | 20 |
| s→q | 20 |

The planted direction matters. Power for one pair does not imply power for
the reverse or for a different pair with fewer opportunities. A count ratio
above 1.33 can easily occur by chance for a rare pair. The surviving texts
are all from one Middle Dutch collection. The [source notes](../t652/sources.md)
document shared works and some automatic readings. These are limited
comparators for the rest of the manuscript tradition.

## Checks and reproduction

Run at the worktree root with the T652 input files and Python with NumPy.
The gate command rewrites the per-text power tables. To repeat a subset,
append text IDs to that command. The report reads existing T665 counts and
p-values and compares O/E with 1.33 using exact expectations.

```sh
run_pairs() {
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t698_pairs.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_pairs fixture
run_pairs gate
git diff --exit-code -- results/t698/gate
run_pairs freeze | diff -u results/t698/gate.md -
run_pairs report | diff -u results/t698/tables.md -
nice -n 10 python3 -I -B scripts/t698_graph.py
```

The original T652 screen reproduced before admitting any block. T665's
inventories, classes and eligibility lists and the ZL eligibility list
matched. The exact null and slot means agreed. On a toy at 1.70, the
power loop matched the original T658 code. Fresh runs reproduced ZL and
D3 byte for byte. The first report check caught a skipped eligibility
row when reading a compact Markdown separator. The reader now checks
both header styles. No power result changed.

| Deliberate fault | Check that stopped the run |
|---|---|
| `run_pairs fixture --mutate=target` | Planted count |
| `run_pairs fixture --mutate=rate` | Multiplier and rounding |
| `run_pairs fixture --mutate=bh` | Multiple-testing cutoff |
| `run_pairs report --mutate=freeze` | Frozen gate |
