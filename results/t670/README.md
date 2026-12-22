# T670 · Too few matched paragraphs to recover the planted effect reliably

**Control failed.** No observed matched or unmatched contrast was
computed. The test cannot decide whether paragraph composition or
the treatment of split words explains the reversal seen in Currier B
in [F451](../t418c2/t418c2.md) and [T667](../t667/README.md).

[Plan](plan.md) · [Inventory, shuffles and every planted interval](tables.md)

![Detections by sample with the minimum at 18 of 20](t670.svg)

## What matching retained

For each eligible paragraph end, take all continuing lines in the
same paragraph with the same number of readable words. Only if there
are no exact matches, take all within one word. Each paragraph has
equal weight. A continuing line cannot replace an excluded ending.
The filtered sample uses T667's exclusions. The unfiltered sample
keeps readable openings and endings even at suspected splits and
before unreadable openings. Both require a readable last word and
at least four readable words.

| Reading | Split filter | Eligible ends | No match | Exact | Within one only | Matched paragraphs | Pages |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | Yes | 420 | 313 | 52 | 55 | 107 | 55 |
| ZL3b | No | 435 | 304 | 68 | 63 | 131 | 60 |
| IT2a | Yes | 435 | 311 | 58 | 66 | 124 | 64 |
| IT2a | No | 451 | 307 | 71 | 73 | 144 | 67 |
| GC2a | Yes | 459 | 336 | 63 | 60 | 123 | 61 |
| GC2a | No | 472 | 321 | 71 | 80 | 151 | 63 |

## Why the control stopped

D measures how much longer the last word is than the mean of the
others, in word-length SDs from eligible continuing lines. Compare
mean continuing D within a paragraph with its final D by subtraction.
The scale and the matched lines stay fixed. Independently shuffle
sorted lengths within each line. Each possible final position has
equal probability, so the expected difference is zero. Enumeration
of those positions agreed with the variance formula in the plan.

| Shuffle check | Result | Limit |
|---|---:|---:|
| Mean of 1,200 standardized draws | +.015554 | absolute ≤ .05 |
| Population variance | .956257 | .9 to 1.1 |
| Largest absolute cell mean in standard errors | 1.53365 | ≤ 3.5 |

The shuffle check passed. The sensitivity check required at least
18 detections in 20 trials in each direction for every cell. Starting
from each shuffled sample, subtract .3 from the D of every matched
continuing line. Separately do the same to the paragraph ends using
the identical shuffle. Count 95% whole-page bootstrap intervals
wholly below zero for the first plant and wholly above for the second.
Each interval uses 2,000 resamples.

| Reading | Split filter | Exact SD under shuffling | Continuing hits | Paragraph-end hits |
|---|---|---:|---:|---:|
| ZL3b | Yes | .131972 | 10 | 16 |
| ZL3b | No | .118817 | 15 | 16 |
| IT2a | Yes | .123037 | 17 | 14 |
| IT2a | No | .113477 | 14 | 16 |
| GC2a | Yes | .125754 | 11 | 15 |
| GC2a | No | .112448 | 14 | 17 |

Even without the split filter most eligible paragraph ends have no
match. In filtered ZL the planted effect is only about 2.27 shuffle
SDs. Sampling variation often leaves zero inside the page interval.
The two directions share shuffled bases, and the readings cover
the same manuscript. The counts describe sensitivity at the specified
effect size. They give no estimate of an observed difference.

## Reproduce the stop

From the worktree root with T667's data and NumPy, run these separately.
The first exits with status 1 after printing the tables. Its output
matched the checked-in tables byte for byte in a fresh process. The
second checks that each pair of intervals differs by .6 at both
endpoints, recounts detections and draws the chart.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t670_match.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t670_graph.py
```

For synthetic checks alone append `--fixture` to the first command.
Each deliberate error stopped at its intended check.

| Script | Option | Rejected error |
|---|---|---|
| t670_match.py | `--mutate=match` | Near matches included despite exact matches |
| t670_match.py | `--mutate=filter` | Unfiltered line before unreadable opener lost |
| t670_match.py | `--mutate=page` | Distinct page merged into another |
| t670_match.py | `--mutate=variance` | Incorrect line variance |
| t670_match.py | `--mutate=plant` | Plant direction swapped |
| t670_graph.py | `--mutate=hits` | Incorrect interval tally |
