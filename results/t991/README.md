# T991 · Recount of T979: one-off words by page half

**Supported.** A recount without T979's code gives the same strata, lines and counts in ZL3b and
IT2a. E, R and two-sided p match to 3 decimals, and to the 5 that `score.json` holds. No case
fails.

[Plan](plan.md) · [Checks](checks.csv) · [Numbers](recount.json)

## Result

| Quantity | ZL3b claimed | ZL3b recount | IT2a claimed | IT2a recount |
|---|---:|---:|---:|---:|
| strata | 406 | 406 | 398 | 398 |
| lines | 1,870 | 1,870 | 1,869 | 1,869 |
| words in top lines | 8,749 | 8,749 | 8,507 | 8,507 |
| one-off words in top lines, T | 1,001 | 1,001 | 957 | 957 |
| E[T] | 965.695 | 965.695 | 937.536 | 937.536 |
| R | 1.037 | 1.037 | 1.021 | 1.021 |
| p, two-sided exact | .083 | .083 | .333 | .333 |

`sd / E` (2.08%, 2.09%) and the lower bounds (.996, .980) match too. They do not enter the
verdict. The gate, controls and "beside" rows were not recounted.

## Order of work

1. `plan.md` was committed before any check (a6f47274).
2. The first pass was run and committed before `scripts/t979_run.py` was read (726f7a4e). Every
   target already matched.
3. The script was then read. It takes the same convention as the first pass on every step below, so
   no number changed. The final run adds the `score.json` comparison and two structure checks.

## Unstated steps

Steps that T979's plan leaves open, with the convention taken from `scripts/t979_run.py`.

| Step | Convention in `t979_run.py` | First pass |
|---|---|---|
| file encoding | latin-1 | same |
| word separator | `.`, `,` and white space, besides `<->` and `<~>` | same |
| `<!...>` comments and other `<...>` tags | deleted without a split, comments first | same |
| alternate reading | `[a:b]` gives `a`, before braces and apostrophes go | same |
| case | kept | same |
| locus type | second character of the code, `@P0` gives P | same |
| page of a locus | the last page header above it | the name in the locus; no line differs |
| "the one-off counts differ" | top and bottom lines of the stratum, pooled, do not all hold one value | same |
| lines and words in top lines | counting strata only | same |
| null | any set of as many lines as are on top, within a stratum | same |
| arithmetic | floating point, numpy | exact integers and fractions; agrees to 5 decimals |

## Checks

* E, R, p and the variance are exact fractions. The mean and variance of the exact distribution
  equal the closed forms.
* The distribution's per-stratum step is checked against brute force on three small cases.
* Every non-comment line of both files parses as a page header or a locus. No markup is left in a
  word, no page has two headers and no locus sits under another page's header.
* Two runs give byte-identical `checks.csv` and `recount.json`, one with `-I` and one without.
* Both input files have the SHA-256 prefixes that T979's `gate.json` records.

## Run

Python 3.10 standard library, one process at below-normal priority, about 1 s.

```
py -3.10 -I scripts/t991_recount.py DL/ivtff results/t991 results/t979/score.json
```
