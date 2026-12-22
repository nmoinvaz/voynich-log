# T988 · Do common words lean early or late inside a paragraph?

**Refuted.** Common Voynich word types show no entry-like order by line inside a paragraph. ZL3b
gives R = 1.121 (p = .067) and IT2a gives R = 1.101 (p = .10). Both are below what 95% of planted
copies reach (R = 1.20).

![R per reading, with controls](t988.svg)

[Plan](plan.md) · [Gate and controls](gate.json) · [Score](score.json)

## Result

A unit is a word type within a language. Its z is the sum of its line positions, over the square
root of the sum of the squared paragraph sums. R is the mean z squared, and chance is exactly 1.

| Measure | ZL3b | IT2a |
|---|---:|---:|
| paragraphs | 491 | 492 |
| kept lines | 2,441 | 2,408 |
| kept words | 16,751 | 16,142 |
| units | 284 | 285 |
| unit tokens | 10,696 | 10,178 |
| R | 1.121 | 1.101 |
| p, paragraph flips | .067 | .103 |
| 5th percentile of planted R | 1.203 | 1.204 |

Lines 3 on and the largest words were to be reported only if supported, so neither was run.

## Gate and controls

| Check | ZL3b | IT2a | Required |
|---|---:|---:|---|
| plant supported, of 200 | 193 | 192 | >= 160 |
| no plant supported, of 200 | 6 | 1 | <= 6 |
| Dioscorides supported, of 20 | 20 | 19 | >= 14 |
| Dioscorides median R | 1.585 | 1.538 | |
| running Bible supported, of 40 | 1 | 1 | <= 3 |
| Timm supported, of 20 | 0 | 0 | reported |

The plant gives 15% of units a lean: each of their tokens, with probability .3, trades places with a
word from a later line. ZL3b's unplanted copies pass at the limit.

| Running Bible, mean R of 10 | ZL3b | IT2a |
|---|---:|---:|
| Latin | 1.043 | .999 |
| Italian | 1.056 | 1.059 |
| German | 1.028 | 1.040 |
| English | 1.014 | 1.017 |

## Limits

* This rules out an order like Dioscorides's entries, not language. Pliny's chapters, read in the
  pilot only (3 draws), showed no lean: R from .96 to 1.12.
* It rules out a lean of the planted size. A weaker one, or one in fewer words, is not ruled out.
  Both readings sit a little above 1, short of p <= .01.
* Paragraph first and last lines and line-end words are left out, so headings or closing formulas
  there are not tested here.
* A lean that runs early in some paragraphs and late in others does not add up in this measure.

## Checks

* `scripts/t988_run.py` gives byte-identical `gate.json`, `score.json` and logs with and without
  `-I`.
* A separate script, sharing no code, parses the IVTFF files again and matches paragraphs, words,
  units and R in both readings. Its own 10,000 flips give p = .065 and .107.
* The script's selftest enumerates every flip of a small case (mean R exactly 1) and checks that the
  plant keeps line lengths and each paragraph's words.
* The gate and controls were committed before the manuscript's line order was scored.
* ZL3b's 6 of 200 unplanted calls is at the limit, and chance gives that many about 2% of the time.
  After scoring, 2,000 more shuffled ZL3b copies gave 29 calls at p <= .01 (1.45%) and 100 at
  p <= .05 (5.0%). The two readings together gave 7 of 400.

## Run

```
t988_run.py REPO DL results/t988 selftest
t988_run.py REPO DL results/t988 gate
t988_run.py REPO DL results/t988 score
t988_graph.py results/t988
```
