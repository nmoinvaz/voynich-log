# T1759: does an ordinary scribe's page lean reach two pages ahead, or only the next page?

**Verdict: supported.** Pages two apart, inside one scribe's work, lean alike in how much they abbreviate.
None of 10,000 shuffled page orders reaches the observed value. The verdict does not say whether this is a
habit that fades at each page turn or a slow drift: both predict it. Rule and choices:
[plan.md](plan.md).

![Likeness of pages one to five turns apart, beside what a habit fading at each turn predicts](t1759.svg)

## Deciding values

11 manuscripts, 1,641 pairs two page turns apart, both ends in one scribe-and-work block.

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Size check, page leans independent | 14 of 1,000 | at most 20 | passed |
| Size check, `z` independent | 11 of 1,000 | at most 20 | passed |
| Power forecast, AR(1) `z` at .46 | 1,000 of 1,000 | at least 970 | passed |
| Positive control | 20 of 20 | at least 18 | passed |
| Lag-two `p` | .0001 | below .01 | **supported** |

The observed mean product is 7.35. The null has median 6.64 and 99th percentile 6.83. The null sits far
from zero because H1's two blocks have mean `z` of +6.3 and -13.3, which every shuffle keeps.

## The lag curve (not deciding)

`rho` is the correlation of `z` less its block's mean, minus the shuffled median.

| Turns apart | Pairs | Mean product | Null q99 | `p` | `rho` | null q99 of `rho` | lag-one `rho` to the `k` | over previous lag |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1,657 | 7.75 | 6.92 | .0001 | .429 | .070 | .429 | |
| 2 | 1,641 | 7.35 | 6.83 | .0001 | .287 | .072 | .184 | .67 |
| 3 | 1,629 | 7.22 | 6.75 | .0001 | .277 | .070 | .079 | .97 |
| 4 | 1,611 | 7.14 | 6.65 | .0001 | .276 | .070 | .034 | 1.00 |
| 5 | 1,596 | 6.92 | 6.56 | .0001 | .207 | .072 | .015 | .75 |

The curve drops from one turn to two, then holds to four. Neither of the issue's pictures fits it alone. A
habit fading at every turn would keep falling by the same ratio. A pure slow drift would not drop at the
first step. It reads as a short part that is mostly gone after one turn, on top of a part that holds over
five pages. The ratios carry no interval, and no test was planned for the difference.

| Reading | `rho` at 1 | 2 | 3 | 4 | 5 | Lag-two `p` |
|---|---:|---:|---:|---:|---:|---:|
| Scribe-and-work blocks (decides) | .429 | .287 | .277 | .276 | .207 | .0001 |
| Without H1 | .441 | .305 | .283 | .288 | .220 | .0001 |
| Whole manuscripts as blocks | .860 | .819 | .815 | .808 | .785 | .0001 |
| Herne, scribe and work held in `z` | .462 | .315 | | | | .0001 |

* Whole manuscripts as blocks give lag-one mean product 7.732, T1752's value exactly.
* Their much higher `rho` is the change of scribe or work, which the named blocks remove.
* **Planted power through labels**: 168 of 200 copies (84%) reach `p` below .01. The forecast on unit `z`
  gave 100%.

## Per manuscript (not deciding)

| ID | Pairs at lag two | Mean product | `p` | `rho` at 1 | 2 | 3 | 4 | 5 | null q99 of lag-two `rho` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D1 | 19 | -0.47 | .848 | .06 | -.18 | .17 | .29 | -.02 | .46 |
| D4 | 9 | -0.01 | .458 | .32 | .02 | -.13 | -.06 | -.28 | .87 |
| H1 | 117 | 85.12 | .0011 | .28 | .05 | .21 | .13 | .04 | .21 |
| H3 | 102 | -0.03 | .572 | .19 | -.02 | .05 | .02 | .00 | .23 |
| H4 | 115 | 0.31 | .0062 | .36 | .23 | .31 | .30 | .15 | .22 |
| H5 | 77 | 9.98 | .0001 | .70 | .59 | .55 | .61 | .57 | .28 |
| H7 | 402 | -0.01 | .560 | .07 | -.01 | -.02 | .04 | .09 | .13 |
| H9 | 80 | 0.22 | .082 | .33 | .15 | .18 | .15 | .24 | .26 |
| H11 | 100 | 1.76 | .0046 | .63 | .46 | .27 | .26 | .20 | .31 |
| H12 | 440 | 0.96 | .0001 | .43 | .41 | .37 | .34 | .26 | .11 |
| H13 | 180 | 3.90 | .0006 | .54 | .28 | .30 | .33 | .22 | .19 |

Five manuscripts have a lag-two `rho` above their own null q99: H4, H5, H11, H12 and H13.

## What the plan got wrong

**The uncentered mean product also reacts to the pages at a block's ends.** H1 has lag-two `p` .0011 on
the deciding statistic and `rho` .048, well inside its null. Seen after the score
([h1.json](h1.json)), splitting each `z` into its block mean and the rest:

| H1, turns apart | Block means squared | Mean x rest (cross term) | Rest x rest | Sum, observed | Null median |
|---:|---:|---:|---:|---:|---:|
| 1 | 83.90 | 1.42 | 0.59 | 85.91 | 83.83 |
| 2 | 83.48 | 1.58 | 0.06 | 85.12 | 83.40 |
| 3 | 83.04 | 1.50 | 0.41 | 84.96 | 82.97 |
| 4 | 82.59 | 1.42 | 0.23 | 84.24 | 82.52 |
| 5 | 82.12 | 1.86 | 0.05 | 84.04 | 82.06 |

H1's excess over its null is mostly the cross term. The rests sum to zero in each block, so at lag `k` that
term is made of the first and last `k` pages of each block. Those pages differ from the rest of their
block. That is page order, so the permutation test is not wrong, but it is not likeness of pages `k` apart.

Both readings of the pool agree, so the verdict stands:

| Lag-two reading of the pool | Value | Null q99 |
|---|---:|---:|
| Mean product, the rule | 7.35 | 6.83 |
| `rho`, block-centered | .287 | .072 |
| Mean product without H1 | 1.38 | 0.87 |
| Mean product, Herne with scribe and work held in `z` | 0.76 | 0.17 |

H1 gives about a sixth of the pooled excess over the null median. A follow-up should center `z` by block
before taking products.

**Other notes.**

* The forecast overstates the power, as the plan expected. It did not matter here: a lower power would
  only have weakened a refutation.
* The issue frames the test as fading habit against drift, and its rule cannot separate them. The plan said
  so before any value.
* The null q99 of `rho` was added to the script after the plan and before the score. It decides nothing.
* The assignment message named the IVTFF files as the loader. The corpus is T1736's medieval manuscripts,
  so no IVTFF file is read.
* No page has lines of two scribes or works, so the majority rule was never used.
* The plot script's first run stopped on a wrong argument type. It was fixed. No value was touched.
* No bar was changed.

## What this does not show

* A scribe's habit apart from a transcription's. Most Herne pages are machine readings.
* A scribe's drift apart from the exemplar's or the text's.
* Anything about Latin scribes, and little about German ones: D1 and D4 have 28 lag-two pairs.
* Anything new about the Voynich. Its fade with distance was too thin to test (T1714).

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, at most 2 processes. `<dl>` is
`~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1759_lag.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1759_run.sh counts <dl> results/t1759 <scratch>` | 0 |
| `sh scripts/t1759_gates.sh <dl> results/t1759 <scratch>` (size, forecast) | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1759_run.sh control <dl> results/t1759 <scratch>` | 0 |
| `sh scripts/t1759_score.sh <dl> results/t1759 <scratch>` (score, power) | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1759_h1.py <dl> results/t1759` | 0 |
| `sh scripts/t1759_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1759_plot.py` | 0 |

The repeat makes `counts.json`, `size.json`, `forecast.json`, `control.json`, `score.json`, `power.json`
and `h1.json` again under `PYTHONHASHSEED=1`. All seven are byte-identical. No value depends on set order.
The loader checked every hash in T1616's `SHA256SUMS` on each run that read the corpus.
