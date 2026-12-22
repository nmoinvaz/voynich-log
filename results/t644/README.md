# T644 · The q above ch skew is confined to adjacent lines

Both readings meet the registered immediate-neighbor rule. The difference
between q above ch and ch above q is large on adjacent lines. It almost
vanishes at greater distances. The distance test uses the difference per
eligible pair because fewer pairs fit at greater distances.

| Reading | Adjacent difference | Two lines apart | Three lines apart | Conditional orientation p | Block p |
|---|---:|---:|---:|---:|---:|
| ZL3b | 40 | −1 | 3 | 2.00e-6 | 0.000200 |
| IT2a | 39 | −1 | −1 | 1.31e-6 | 0.000200 |

[Plan](plan.md) · [Rates, controls, descriptive pairs and omissions](tables.md) · [Earlier counts](../t643/README.md)

The orientation test holds each paragraph's total number of q and ch
neighbors fixed. It uses the exact forward count distribution given those
totals. The first, second and last lines remain fixed, so the orientations
can have different probabilities. The block test moves a middle line by at
most two places. None of 5,000 block shuffles in either reading reached the
observed difference. The reported p includes one extra draw in both numerator
and denominator. The largest p after dropping a page or a quire stayed
below .001 for each of these tests in both readings.

## What an early q preference can explain

The drift control favors q early and ch late without forcing neighbors.
A weak pull raised the average difference slightly. A strong one placed
other openings between the groups and reduced the number of q above ch
pairs. No tested strength approached the observed difference.

| Reading | Closest strength | Mean difference at closest strength | Difference at full sort | Observed |
|---|---:|---:|---:|---:|
| ZL3b | 0.1 | 14.132 | 0 | 40 |
| IT2a | 0.2 | 12.784 | −1 | 39 |

Every ordered plant passed. No drift plant passed the joint rule. These
drift controls are weaker than the observed skew, which limits what they
rule out. Other local layout habits could produce a similar pattern. The
issue's phrase “eye on the line above” is a hypothesis about behavior.
We can establish an association between adjacent openings only.

The descriptive o above q and d above q pairs also have their largest
positive differences per pair on adjacent lines. T586 selected the pairs
on ZL. The two readings share pages and the probabilities do not correct
for that selection. No translation or writing mechanism follows from them.

## Reproduction

From this worktree with NumPy and the standard sibling checkouts, run

```sh
nice -n 10 python3 -I -B scripts/t644_position.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t644/tables.md -
nice -n 10 python3 -I -B scripts/t644_audit.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

The tables matched byte for byte. The separate check uses T643's loader and
labeled middle-line counts. It combines distributions of signed differences
instead of forward counts and directly loops over the three distances.
The exact orientation tails agreed at displayed precision and all differences
matched. Synthetic enumeration, block and distance checks detected the
deliberate errors `--mutate=condition`, `--mutate=block` and `--mutate=distance`
on the first command before the pipe. The second caught `--mutate=lag`.
