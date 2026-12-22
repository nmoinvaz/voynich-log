# T693 · Both testable hands in B end continuing lines with shorter words

**Shared under the registered rule.** In ZL, the intervals for hands 2 and 3 lie
entirely below zero. Both hands end paragraphs with longer words on average.
Hand 5 has a negative estimate on continuing lines too, but could recover the
planted shortening in only four trials. It remains descriptive. This finding
does not establish that every scribe used the same practice or why.

[Gate, losses and calibration](plan.md) · [Continuing and paragraph-final results](tables.md)
· [Transcription sources](../t442/sources.md)

![ZL word length at continuing and paragraph-final line ends](t693.svg)

## Continuing lines

D is the last word length minus the mean of the other lengths on the same line,
divided by the population word-length SD of that hand's continuing sample in
that reading. Average D equally over lines. Low and high give a 95% percentile
interval from 2,000 whole-page resamples. Null SD describes variation in mean D
under random order within each line. Only the two testable ZL B rows decide.

| Reading | Hand | Main-gate | Pages | Lines | Mean | Low | High | Null-SD | Mean/null-SD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL3b-A | 1 | pass | 112 | 794 | +0.025082 | -0.053957 | +0.105159 | 0.0371981 | +0.6743 |
| ZL3b-B | 2 | pass | 46 | 804 | -0.185135 | -0.266191 | -0.103101 | 0.0363870 | -5.0879 |
| ZL3b-B | 3 | pass | 28 | 554 | -0.317177 | -0.388998 | -0.237830 | 0.0435327 | -7.2860 |
| ZL3b-B | 5 | fail | 7 | 50 | -0.438967 | -0.903957 | -0.257057 | 0.1427483 | -3.0751 |
| IT2a-A | 1 | fail | 112 | 788 | -0.029048 | -0.111837 | +0.057706 | 0.0377659 | -0.7692 |
| IT2a-B | 2 | pass | 46 | 811 | -0.298892 | -0.386543 | -0.202897 | 0.0361948 | -8.2579 |
| IT2a-B | 3 | pass | 28 | 555 | -0.440635 | -0.529043 | -0.344899 | 0.0435881 | -10.1091 |
| IT2a-B | 5 | fail | 7 | 51 | -0.392718 | -0.796013 | -0.207739 | 0.1434023 | -2.7386 |
| GC2a-A | 1 | pass | 112 | 747 | +0.109680 | +0.019694 | +0.202508 | 0.0387141 | +2.8331 |
| GC2a-B | 2 | pass | 46 | 782 | -0.230740 | -0.293946 | -0.164521 | 0.0366905 | -6.2888 |
| GC2a-B | 3 | fail | 28 | 529 | -0.309899 | -0.395053 | -0.222012 | 0.0439072 | -7.0580 |
| GC2a-B | 5 | fail | 7 | 43 | -0.451114 | -0.919981 | -0.114517 | 0.1548979 | -2.9123 |

The IT and GC point estimates agree in direction for both deciding hands. They
describe the same pages. GC's rendering also used ZL and IT as references.
GC hand 3 fell one trial short of its gate. For the A comparison, ZL hand 1's
interval includes zero. The corresponding GC interval is positive.

## Controls and scope

Use [T667's lines](../t667/plan.md) and [T668's ZL hand assignments](../t668/plan.md)
in all readings. A pages assigned to hand 3 stay outside the hand 1 comparison.
B pages without a hand stay outside the hand-specific estimates. The ZL header
assigns f85r2 to hand 2. No alternative attribution enters this test.

The original T667 inventories and all pooled main and paragraph-final contrasts
reproduced to printed precision. On sorted line lengths, exact permutation variance
agreed with the independent sums-of-squares formula. Each power trial shuffled
within lines before reducing each last length by .12 text SD. The synthetic shift
was continuous. Detection required the planted upper page endpoint below zero.

| Check | Measured | Required |
|---|---:|---:|
| Absolute mean across 2,400 standardized shuffles | 0.004628 | ≤ 0.05 |
| Pooled variance | 1.004565 | 0.9 to 1.1 |
| Largest absolute text mean in standard errors | 1.73338 | ≤ 3.5 |
| ZL B hand 2 detections | 19/20 | ≥ 16 |
| ZL B hand 3 detections | 16/20 | ≥ 16 |
| ZL B hand 5 detections | 4/20 | ≥ 16 |

The list was frozen at `18de969` before measuring per-hand D. For [paragraph ends](tables.md#paragraph-ends)
the main-gate column refers to continuing lines only. Paragraph ends keep each
hand's continuing-line SD. All end-of-paragraph estimates are descriptive.

The two testable hands may differ in subject matter, paragraph structure and
writing space. A page interval does not cover those differences, uncertain word
divisions or hand attribution. This test does not compare the magnitudes directly.

## Reproduction

Run from the worktree root with T667's local inputs and NumPy. The scoring script
recomputes the gate and checks its exact match with the committed plan.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t693_hands.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t693/tables.md -
nice -n 10 python3 -I -B scripts/t693_graph.py
```

Append `--gate` to the first Python command for controls only. A fresh process
reproduced the tables byte for byte. Each fault below triggered the expected
check and exited nonzero.

| Option | Check |
|---|---|
| `--mutate=hands` | T668 hand grouping |
| `--mutate=cut` | Recovery threshold |
| `--mutate=zero` | Endpoint touching zero |
| `--mutate=sign` | Direction of the planted shift |
| `--mutate=variance` | Exact null SD |
| `--mutate=freeze` | Frozen power list |
| `--mutate=pooled` | Reproduced T667 contrasts |
