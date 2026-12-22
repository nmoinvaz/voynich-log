# T687 · Inside-word slope stopped at the planted control

**No observed slope was computed.** D3 recovered the planted decline in 14 of 20 trials.
The [plan](plan.md) required at least 18 in each text. Every simulated D3 mean shifted by
the intended amount, but six page intervals reached zero or above. All other plants passed.
The failed control leaves the question of an interior decline unanswered.

![Recovery of a planted negative slope in the four control texts](t687.svg)

[Complete losses, shuffle diagnostics and plant results](tables.md) · [Panel sources](../t652/sources.md)
· [Transcription sources](../t442/sources.md)

## Calibration

The null exchanges only the inside words of each eligible line. Each line contributes
one least-squares slope of length in text SDs against relative position. The permutation
expectation is zero. The exact SD of the average slope follows from each line's length
multiset. Two formulas agreed, and exhaustive permutations of a toy line verified the
variance. The following checks passed before the decision to stop.

| Shuffle check | Measured | Required |
|---|---:|---:|
| Mean across 5,400 standardized draws | −0.032698 | absolute ≤ 0.05 |
| Population variance | 0.998854 | 0.9 to 1.1 |
| Largest absolute text mean in standard errors | 2.81165 | ≤ 3.5 |

The plant adds a linear decline of 0.2 text SD from the first inside word to the last
after shuffling. Each trial uses the same 2,000-draw whole-page percentile procedure
planned for the observations. Detection requires the upper 95% endpoint below zero.

| Text | Trials | Minimum | Maximum | Highest-upper | Passes |
| --- | --- | --- | --- | --- | --- |
| B3 | 20 | -0.339150 | -0.123624 | -0.017530 | 20 |
| D3 | 20 | -0.357331 | -0.063962 | +0.145038 | 14 |
| H1 | 20 | -0.235111 | -0.176443 | -0.150432 | 20 |
| ZL3b-B | 20 | -0.273844 | -0.128392 | -0.054917 | 20 |

D3 lost 1,172 lines at the six-word minimum. The plant spans only about 2.14 of
D3's exact shuffle SDs. This limits power even though the arithmetic shift was correct.
D4 has very few eligible lines and a large null SD, which would make a comparison
against the lowest panel mean sensitive to sampling. Both remain in the frozen panel.

## Eligible lines and exact shuffle SD

Start from T667's continuing lines. Exclude unreadable openers after fragment removal,
paragraph or block starts, and lines shorter than six retained words. Keep the text SD
of all retained words, then remove both ends for the slope. The planned third-specific
fits keep positions at or below one third and at or above two thirds on the original
inside scale. Neither the full nor the third-specific fits ran on observed order.

Null SD describes the mean slope under permutations. It is distinct from the
whole-page sampling uncertainty in a fitted slope.

| Text | Pages | Lines | Exact null SD |
|---|---:|---:|---:|
| F1 | 66 | 3391 | 0.0229592 |
| B2 | 10 | 588 | 0.0531803 |
| B3 | 17 | 806 | 0.0481037 |
| V06 | 56 | 583 | 0.0562535 |
| VA | 30 | 1024 | 0.0357321 |
| VC | 57 | 755 | 0.0436591 |
| D1 | 21 | 1218 | 0.0386105 |
| D2 | 27 | 340 | 0.0751140 |
| D3 | 36 | 255 | 0.0936479 |
| D4 | 10 | 11 | 0.4162986 |
| P1 | 20 | 396 | 0.0535381 |
| H1 | 121 | 7003 | 0.0158922 |
| H2 | 62 | 674 | 0.0496885 |
| H3 | 122 | 1762 | 0.0295799 |
| H4 | 113 | 563 | 0.0589599 |
| H5 | 82 | 1291 | 0.0392466 |
| H7 | 451 | 5936 | 0.0175499 |
| H9 | 88 | 935 | 0.0435936 |
| H11 | 106 | 3786 | 0.0204836 |
| H12 | 444 | 6552 | 0.0162893 |
| H13 | 184 | 4392 | 0.0213773 |
| ZL3b-A | 111 | 525 | 0.0497699 |
| ZL3b-B | 82 | 1043 | 0.0321934 |
| IT2a-A | 110 | 500 | 0.0517879 |
| IT2a-B | 82 | 1050 | 0.0323188 |
| GC2a-A | 110 | 486 | 0.0521994 |
| GC2a-B | 82 | 968 | 0.0326264 |

[T667](../t667/tables.md) compared first and last words against the other words
on each line. Those contrasts include the endpoints and cannot determine the slope
after both are removed. The earlier position analyses F121 and F133 motivated #289.
They do not supply a result under this rule.

## Reproduction

Run at the worktree root with T667's cache and NumPy. The first command intentionally
exits with status 1 and `control gate failed` after printing the tables. A fresh process
reproduced the same stop and byte-identical output.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t687_slope.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t687_graph.py
```

The first synthetic fixture used a dictionary that raised on missing word pairs.
It stopped before reading the sample. Matching the reader's zero-default Counter fixed
the fixture. The registered rule and thresholds stayed unchanged. Each deliberate fault
below stopped at the corresponding check when appended as `--mutate=NAME`.

| NAME | Check |
|---|---|
| start, unreadable, short | Eligible lines |
| third | Local slope on a bent toy line |
| noise | Exact interior variance |
| sign | Planted shift |
| touch | Decision at a touching interval |
| list | Frozen panel |
| variance, limit | T667 variance and calibration bounds |
| edge, split, page, plant | T663 contrast, split, resampling and plant fixtures |
