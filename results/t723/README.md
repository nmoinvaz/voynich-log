# T723 · Word length on lines that all three readers agree on

**All three traits are untestable at half the original effect.** No clean
sample reached the required 16 detections in 20 trials. This limits the
robustness test even for rows whose observed intervals exclude zero.

In B the last word on a continuing line is shorter on average in both
subsets. The paragraph-final contrast in B is near zero on clean lines.
In A the line-opening contrast is near zero on clean lines. These are
descriptive differences. Selection can change the kinds of lines that
remain, and the intervals below do not test differences between subsets.

[Plan](plan.md) · [Frozen gate and exclusions](gate.md) · [Complete estimates](tables.md)

| ZL section and target | Clean / eligible | Clean share | Hits / 20 | Full D | Clean D (95% interval) | Remaining D (95% interval) |
|---|---:|---:|---:|---:|---|---|
| A continuing last | 168/829 | 20.27% | 1 | +.011 | +.150 [.002, .309] | −.024 [−.115, .059] |
| A continuing first | 168/813 | 20.66% | 7 | +.181 | +.020 [−.132, .180] | +.223 [.135, .312] |
| A paragraph last | 27/137 | 19.71% | 6 | +.465 | +.634 [.141, 1.109] | +.423 [.246, .614] |
| B continuing last | 205/1,432 | 14.32% | 10 | −.245 | −.417 [−.543, −.293] | −.216 [−.277, −.157] |
| B continuing first | 205/1,414 | 14.50% | 2 | +.148 | +.194 [.089, .311] | +.140 [.078, .202] |
| B paragraph last | 93/420 | 22.14% | 5 | +.265 | +.009 [−.210, .238] | +.338 [.232, .435] |

![Selected and remaining line estimates with page intervals](t723.svg)

## Selection

Before the length filters, clean lines account for 364 of 1,557 paragraph
text lines in A and 385 of 2,467 in B. Clean requires matching original
word sequences at the same page and line number across ZL3b-n, IT2a-n
and converted GC2a. Any unreadable word or uncertain space disqualifies
the line. The [inventory](gate.md#zl-inventory) counts each reason once,
from left to right. Uncertain spaces exclude the most lines in both
sections. Agreement cannot rule out shared errors. The GC conversion
itself uses the other readings.

The initial [T653](../t653/README.md) alignment check found unanimous
one-token lines with no second position to compare. We explicitly excluded
singletons before the gate. The inventory also counts singletons where
other readers disagree. The sole missing locus falls outside the eligible
length samples. Thus every remaining-line estimate uses aligned lines
that failed at least one clean criterion.

Use [T667](../t667/README.md) paragraph and split rules and [T704](../t704/README.md)
variant i, with paragraph starts included. Subtract the mean length of
the other readable words on the same line from the target length. Divide
by the full ZL section SD of continuing-line word lengths. The observed
D is the line mean. Resample whole pages with replacement, preserving
line multiplicities. Intervals are the middle 95% of 2,000 draws from
Random(723), conditional on the scale and selection.

## Checks and reproduction

Each [T693](../t693/README.md) style trial starts with a fresh shuffle within
each sorted clean line. Shift the shuffled target length by half the full
D in the original direction, converted to glyph units. Verify the exact
shift in the mean and both endpoints. A hit requires the whole interval
on the planted side of zero. A continuing last was descriptive from the
start because its full interval includes zero.

T653 inventories, T667 and T704 ordered samples and published full
contrasts with their original intervals matched before the gate.
The gate was committed before clean D. Each score run checks the gate
byte for byte. Weighting the two subgroup means by their line counts
recovers the full mean in every row. A fresh run reproduced the tables.

From the worktree root with NumPy and the T667 data cache run

```sh
run_clean() {
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t723_clean.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_clean fixture
run_clean gate | diff -u results/t723/gate.md -
run_clean score | diff -u results/t723/tables.md -
nice -n 10 python3 -I -B scripts/t723_graph.py
```

Each deliberate error stopped at the intended check.

| Command | Failure |
|---|---|
| `run_clean fixture --mutate=comma` | Lost uncertainty flag |
| `run_clean fixture --mutate=page` | Wrong bootstrap denominator |
| `run_clean fixture --mutate=sign` | Reversed shift |
| `run_clean fixture --mutate=tie` | Half-size decision boundary |
| `run_clean score --mutate=gate` | Altered saved gate |
