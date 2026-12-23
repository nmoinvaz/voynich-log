# T1668 · Independent recount of T1661

**Supported.** T1661's values follow from its stated rule. All 113 deciding checks pass, both gates
pass and the call is `supported`. All 56,095 CSV cells also match. Issue #1271.

## Deciding values

| Quantity | T1661 | Recount |
|---|---:|---:|
| Aligned lines | 1618 | 1618 |
| Agreed / all twin memberships | 5425 / 5764 | 5425 / 5764 |
| D, agreed tokens | .04330 | .04330 |
| D, all aligned twin tokens | .04159 | .04159 |
| Share | 1.04099 | 1.04099 |
| Upper-tail p | 1/10001 | 1/10001 |
| Exact null SD | .00649391 | .00649391 |

## Gates and draw-based values

| Quantity | T1661 | Blind draws | Judged draws |
|---|---:|---:|---:|
| Forecast passes of 10000 | 9991 | 9989 | 9991 |
| Null mean | -.00005270 | .00001727 | -.00005270 |
| Null sample SD | .00655001 | .00653538 | .00655001 |
| Null 99th percentile | .01489369 | .01497950 | .01489369 |
| Planted passes of 20 | 20 | 20 | 20 |
| Planted mean D | .03620 | .03498 | .03620 |

Both columns pass within the tolerances of [plan.md](plan.md). Judged draws use the two draw-order
conventions read from T1661's code after the blind counts, as the issue's rule requires.

## Unstated steps

| Step | Choice before counts | T1661's code | Effect |
|---|---|---|---|
| Null draw order | one draw across all lines, then the next | all 10000 shuffles of a line, then the next line | draws only, table above |
| Plant random numbers | one per slot pair with unequal coefficients | one per slot pair, ties included | planted mean .03498 to .03620 |
| Plant tie-break | pairing blind to slot position | the same: positions shuffled against sorted values | see "One error" |
| Dot product | `math.fsum` of products (3.10) | `math.sumprod` (needs 3.12+; T1661 ran 3.14) | none at printed digits |
| Sorted bags | coefficients ascending, lines in IT2a order | the same | none |
| 99th percentile | 9900th smallest of 10000 | the same | none |
| Sample SD | divisor n - 1 | the same | none |
| Varying line | exact rationals differ | floats differ (`r[0] != r[-1]`) | none, 1342 lines |
| Loader | written from the plans | `t1600.load` over `t442_ivtff.tokens` | none on any count |
| `[a:b]` and comments | comments removed first | alternatives resolved first | none |
| Spaces inside a word | ends stripped | all removed | none |
| Word left empty by apostrophe removal | not a word | kept as an empty word | none |
| `@nnn;` in GC2a | unmapped unit, word dropped | the same | none |
| Folio `fRos` | in | in | none |
| "No dropped slots" | no reading dropped a word | token count equals kept count, each reading | none, 1545 lines |
| t/k twins | each `t` in turn | the same | none |
| D | twins with both forms present | the same | none |
| Disagreement fifths and forms | lone reader, per membership | the same | none |

The loader keeps letters inside braces, as the committed code does. No older loader was needed.

## One error in the blind pass

The first pass (9c046b20) paired slots after a stable sort of the shuffled line. Tied coefficients,
mostly zeros, then kept their position order, so the plant averaged .02655 instead of the rule's
.035. The fix (09165bba) pairs slots by their place in the sorted bag. 400 copies then averaged
.03497. T1661's .03620 was already known from its README. The fix was made before any T1661 script
was read. No count or D depends on the plant.

## How independent

- Plan 16efc4e0 preceded every count. Counts and the fix to my plant were pushed before any
  T1661 CSV or script was opened.
- T1661's README was read first, as the rule requires, so the targets were known.
- I recounted T1652 (T1658) and wrote T1615 and T1640, which share T1607's twin rule.
- My notes from the T1041 and T1051 recounts record conventions of `scripts/t442_ivtff.py`, which
  T1661's loader imports. The loader is therefore not fully blind. It was not reopened before the
  counts.

## Limit on the reading

The recount checks the numbers and the rule's call. The agreed pool is 94.1% of all memberships, so
the share compares two samples that mostly overlap. Agreement also cannot rule out a bias all three
readings share. T1661's README says the readings share pages and can share biases, and that "in the ink" is
stronger than agreement establishes. I agree. No decoding was attempted.

## Reproduce

Python 3.10, standard library, one process, below-normal priority, from the repository root.
`DL` is the folder holding the three `.txt` files. The compare step needs
`origin/runs/i1264-t1661` fetched.

```
py -3.10 -B -s scripts/t1668_recount.py DL results/t442/t442b_tables.json results/t1668
py -3.10 -B -s scripts/t1668_compare.py results/t1668 results/t1668/checks.csv
py -3.10 -B -s scripts/t1668_compare.py results/t1668 OTHER.csv --mutate
```

| Run | Exit |
|---|---:|
| recount, hash seeds 0 and 1 | 0, 0 |
| compare, both runs | 0, 0 |
| compare `--mutate` (one count and one cell altered) | 1, expected |
| byte comparison of the 18 output files | identical |

[checks.csv](checks.csv) lists each check by file and line. It has no failing case.
[counts.json](counts.json), [null.json](null.json), [null_blind.json](null_blind.json) and
[tables/](tables) hold the values.
