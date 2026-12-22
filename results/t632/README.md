# T632 · The line-opening pattern survives a second transcription

**Replicated.** In both Currier sections and both readings, words beginning with y or t
open later lines more often than a random word from the same line would. Words beginning
with ch open them less often. All prespecified shares agree in direction and within
the 20% relative tolerance, both overall and on later lines.

The table asks how often a y-word opens its line. The denominator includes every y-word
on the specified lines. Shuffled shares use IT2a line compositions.

| Section | Paragraph line | ZL3b | IT2a | IT2a shuffled |
|---|---|---:|---:|---:|
| A | First | 3.37% | 6.32% | 12.24% |
| A | Later | 37.07% | 37.10% | 15.44% |
| B | First | 4.69% | 4.69% | 10.43% |
| B | Later | 41.35% | 42.79% | 12.05% |

First lines alone were descriptive. In both readings y falls below expectation there,
while t is especially frequent in the first slot. An explanation involving all line
starts equally would need to account for this distinction. The two readings cover the
same pages. These data identify a positional pattern without identifying a cause,
a substitution or a word meaning.

## Checks

The [new plan](plan.md) tests opening shares directly. The stopped T626 run remains
a control failure. No comparison of consecutive openings is decided here.
The [full tables](t632.md) include z scores in units of the within-line shuffle SD.
Those scores describe the random-word model. They do not measure transcription error.

The analytic expectation and variance matched exhaustive enumeration on every retained
line of up to eight words. The exact arithmetic and enumeration use the same parsed
lines. The former counts eligible words and the latter visits every order of positions.
Removing one toy hit halted the test. All tested ZL means agreed with T611's simulations
to within 0.36%. A second process reproduced all rows byte for byte.

From the voynich-log worktree with standard data locations, run

```sh
nice -n 10 python3 -I -B scripts/t632_shares.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t632/t632.md -
```

Use `--mutate=drop` with the Python command alone to check the deliberate failure.
