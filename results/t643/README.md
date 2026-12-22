# T643 · q above ch is more frequent than paragraph inventories predict

The direction test passes in both readings. The excess is concentrated in
the forward count. The reverse count stays close to expectation. Keeping
the first, second and last lines fixed already favors the forward direction.

| Reading | q above ch | Expected | ch above q | Expected reverse |
|---|---:|---:|---:|---:|
| ZL3b | 63 | 37.106 | 23 | 24.673 |
| IT2a | 62 | 35.753 | 23 | 24.386 |

| Reading | Forward minus reverse | Upper tail for forward | Upper tail for difference |
|---|---:|---:|---:|
| ZL3b | 40 | 6.83e-12 | 1.62e-7 |
| IT2a | 39 | 8.74e-13 | 9.09e-8 |

[Plan](plan.md) · [Controls, line mobility and section counts](tables.md)

The null exchanges only middle lines in each paragraph. Each paragraph
keeps its own inventory of openings. The table gives exact upper tails
under that null, rounded for display. Only 66 ZL and 63 IT2a paragraphs
can change either count. The verdict pools Currier A and B.

T586 first selected the pair on ZL. Both readings describe the same pages.
The probabilities are for this pair, without adjustment for prior selection.
The comparison supports an ordering effect under this shuffle. A tendency
for q to appear earlier than ch within a paragraph could also produce one.
The test does not isolate a response to the immediately preceding line.
It establishes no word meaning.

## Checks

Both ordered controls reached twice the expected count rounded to the
nearest integer. All ordered plants passed. One ZL control that fixed the
total number of neighbors without specifying direction also passed. None
of the IT2a neighbor controls or the unmodified shuffles did. The exact
power column conditions on the stated planted count. It does not measure
power at every effect size.

The toy check enumerates every distinct arrangement on short synthetic
pages. A separate check after calibration places individually labeled
middle lines left to right and combines one-dimensional distributions.
It shares the loader, paragraph boundaries and opening classes. It matched
the joint probabilities for each paragraph and both pooled tails exactly.
A second run gave identical tables.

From the worktree with NumPy and standard sibling checkouts, run

```sh
nice -n 10 python3 -I -B scripts/t643_exact.py
nice -n 10 python3 -I -B scripts/t643_order.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t643/tables.md -
nice -n 10 python3 -I -B scripts/t643_check.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

The last command prints the observed and expected counts in the first table.
For deliberate failures use `--mutate=reverse` or `--mutate=neighbors` with
the first command, `--mutate=tail` with the second before the pipe, or
`--mutate=mass` with the last.
