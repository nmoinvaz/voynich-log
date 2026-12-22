# T896: does the word after a mid-line m open like a new line?

**Refuted.** The word after a mid-line `m` opens like the word after `l` or `n`. It is more
line-start-like only than the word after `r`.

The unit is the line-start mean score minus the mid-line mean score. Supported needed all three d at
.25 or more. Refuted needed the smallest d plus 1.96 SE below .25.

| reading | against | m pairs | d | SE | d + 1.96 SE | p (higher) |
|---|---|---|---|---|---|---|
| ZL3b | r | 207 | +0.47 | 0.10 | 0.66 | .00001 |
| ZL3b | l | 205 | -0.08 | 0.09 | 0.08 | .84 |
| ZL3b | n | 212 | +0.01 | 0.09 | 0.19 | .45 |
| IT2a | r | 221 | +0.43 | 0.09 | 0.61 | .00001 |
| IT2a | l | 217 | -0.10 | 0.08 | 0.07 | .88 |
| IT2a | n | 222 | -0.01 | 0.09 | 0.16 | .56 |

## Gate

Run and pushed before any word after a mid-line `m` was read. Counts are of 1,000 trials.

| stand-ins | bar | ZL3b supported | IT2a supported | ZL3b refuted | IT2a refuted |
|---|---|---|---|---|---|
| r-like, q .67 | >= 900 | 995 | 998 | 0 | 0 |
| l-like, q 0 | <= 10 | 2 | 2 | 749 | 792 |
| n-like, q 0 | <= 10 | 1 | 0 | 737 | 786 |
| r-like, q 0 | none | 0 | 0 | 1000 | 1000 |
| r-like, q .50 | none | 399 | 464 | 45 | 32 |

A restart at q .50 beyond `r` would be supported less than half the time.

## Beside, no verdict

A and B apart:

| reading | language | d_r | d_l | d_n |
|---|---|---|---|---|
| ZL3b | A | +0.68 | -0.08 | +0.17 |
| ZL3b | B | +0.22 | -0.09 | -0.13 |
| IT2a | A | +0.61 | -0.09 | +0.11 |
| IT2a | B | +0.21 | -0.14 | -0.13 |

As a scale, the word after a drawing gap scored the same way gives d_r .72 / .75, d_l .52 / .53 and
d_n .56 / .56 (ZL / IT2a), all p .00001. The measure does see a restart where the drawing breaks the
line.

First glyph of the next word, ZL3b, certain spaces:

| after | y | d | s | t | mean score |
|---|---|---|---|---|---|
| m | 3.4% | 7.8% | 4.9% | 0.5% | -0.53 |
| r | 4.1% | 4.6% | 1.6% | 0.5% | -0.76 |
| l | 2.5% | 12.8% | 2.7% | 1.9% | -0.51 |
| n | 4.8% | 7.2% | 1.4% | 0.4% | -0.60 |
| drawing gap | 16.1% | 18.7% | 10.2% | 0.0% | -0.04 |
| mid-line | 3.6% | 7.7% | 2.4% | 1.9% | -0.51 |
| line start | 17.5% | 18.4% | 12.2% | 6.6% | +0.48 |

Across a comma there are 2 to 4 `m` pairs per closer in ZL3b and none in IT2a, which has no commas.
Nothing can be read from it.

## Checks

- Gate and run regenerate byte-identical with and without `-I`, under other hash seeds.
- A separate script with its own parser gives the same pair counts and the same six d values to four
  decimals.
- Post hoc: the raw difference against `r` is .29 / .27 and matching within page raises it to
  .40 / .36. Under no matching, page, next-is-last or language do d_l or d_n leave -.10 to +.10.

## Limits

- Refuted is about an excess over `l` and `n`. It does not say what `m` is.
- The `r` contrast is between words ending in `m` and in `r`, which differ in more than the last
  glyph. It does not test m = r at line ends (F383, F388).

## Files

`plan.md`, `gate.csv`, `result.csv`, `shares.csv`, `verdict.csv`, and `scripts/t896_restart.py`
(`gate|run REPO`).
