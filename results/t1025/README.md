# T1025 · Independent recount of T880 (#628)

**Supported.** T880's site counts reproduce exactly and its expected shares to one decimal of a percent. All 12
decision checks passed on the blind pass, before any T880 or T442 script or CSV was read.

| Reader | Sites | Matches / sites | Observed | Expected | Exact upper p | Verdict |
|---|---|---:|---:|---:|---:|---|
| FG2a | All | 402 / 661 | 60.82% | 54.94% | .00004217 | reproduced |
| CD2a | All | 195 / 298 | 65.44% | 56.52% | .00002704 | reproduced |
| FG2a | Equal length | 232 / 373 | 62.20% | 57.34% | .01023 | reproduced |
| CD2a | Equal length | 120 / 194 | 61.86% | 53.15% | .001354 | reproduced |

With the reviewed conventions all 65 rows of [checks.csv](checks.csv) pass, so it names no failing case. They
include the reference-unit and exclusion tables, pooled side rows, page counts, X and its expectation, both margin
SHA-256 digests, cutoffs, false-call rates, power and the 200-draw call counts. [compare.csv](compare.csv) finds
0 mismatched cells across seven T880 CSVs, and each file's altered-cell control is caught.

## Unstated steps

Effects are measured by switching one convention back to the blind choice ([unstated.csv](unstated.csv)). Every
differing position is listed by file and line in [cases.csv](cases.csv).

| # | Step | Reviewed code | Blind choice | Effect |
|---:|---|---|---|---|
| 1 | Page ids | `f<n>r/v<n>` only, so `fRos` is skipped | every page | unpaired lines 1, blind 12 (ZL3b-n.txt:5307-5308, 5420-5430) |
| 2 | Unmapped FG or CD unit | that unit becomes `?`, the rest renders | whole word `?` | pooled side rows only (below) |
| 3 | `[x]` with no colon | resolves to x | brackets kept | none |
| 4 | P lines | locus type starts with P | same | |
| 5 | `@nnn;`, `?`, `'` | kept, word unreadable (`[a-z]+` only) | same | |
| 6 | FSG `DZ HZ PZ FZ` | one unit each | same, by longest match | |
| 7 | Reference counts | each agreed slot adds one | same | |
| 8 | Exclusion order | tie, missing line, unequal count, neither, length | same | |
| 9 | T409 glyphs | `cth ckh cph cfh ch sh`, else one letter | same | |
| 10 | Margin digest input | `repr` of the page-sorted list of tuples | same | |
| 11 | 200-draw sampler | `Random(880)`, FG then CD, uniform then tilted, bisect on integer weights | not tried | call counts only |

| Pooled side row (positions / ZL / IT2a / neither) | Reviewed | Blind |
|---|---:|---:|
| FG2a | 1154 / 312 / 589 / 253 | 1154 / 311 / 585 / 258 |
| CD2a | 524 / 263 / 134 / 127 | 524 / 260 / 128 / 136 |

The 5 FG2a and 9 CD2a positions behind that difference are words partly unreadable on both sides: with unit-wise
rendering two strings holding `?` can compare equal. This is in T442b's side rows, which T880 uses as a gate. Such
words fail `[a-z]+` and reach no T880 site.

## How independent

- Own reader, renderer, ranking, exclusions and exact tails. Nothing from T880 or T442 is imported.
- The blind pass (commit b1c6d1ac) used #628, #483, the T880 README and plan, the T442 plan and notes and
  `t442b_tables.json`. The expected numbers were known from the README while it was written.
- Shared: the transcription files and the T442b FSG and Currier tables, which were not relearned.
- Fitted after reading the code: rows 1 to 3 and 11. None changes a decision check.
- The call counts and trial draws reuse the reviewed sampler, so they confirm a replay only.

## Method and replay

Expectations and tails are exact integers and fractions. Controls: exhaustive assignment on a toy, a run without
page removal (different margins), and swapped references (same matches and p). Python 3.10.0 standard library,
one process at below-normal priority, about 1 s a run. Two runs gave byte-identical CSVs. All runs exited 0.

```sh
python3 -I -B scripts/t1025_recount.py DATA/ivtff results/t442/t442b_tables.json results/t1025
python3 -I -B scripts/t1025_compare.py DATA/ivtff results/t442/t442b_tables.json results/t1025
```
