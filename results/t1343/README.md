# T1343: independent recount of T630 (issue #946)

**Verdict: supported.** All deciding values match. Lag-2 O/E is 1.178 (A) and 1.113 (B), at or
below the chain's 95th percentile in both, so "one-line tie suffices" and F713's "refuted" follow.
They match under T630's parse conventions, taken from its code after the blind counts were pushed.

## Deciding rows

| Row | Value | Lang | T630 | Recount | Tolerance | Verdict |
|---|---|---|---:|---:|---:|---|
| D1 | lag-2 pairs | A | 1089 | 1089 | exact | match |
| D1 | lag-2 pairs | B | 1511 | 1511 | exact | match |
| D2 | lag-2 O/E | A | 1.178 | 1.17776 | .0117 | match |
| D2 | lag-2 O/E | B | 1.113 | 1.11284 | .0087 | match |
| D3 | chain mean | A | 1.271 | 1.27594 | .0167 | match |
| D3 | chain mean | B | 1.018 | 1.01842 | .0121 | match |
| D4 | chain p95 | A | 1.419 | 1.42488 | .0261 | match |
| D4 | chain p95 | B | 1.135 | 1.12922 | .0251 | match |
| D5 | above p95 | A | no | no | same call | match |
| D5 | above p95 | B | no | no | same call | match |

F713's 1.18, 1.11, 1.42 and 1.14 are the roundings of T630's figures.

D2 to D4 use independent stdlib draws. T630's O/E turns out to be against the exact expectation,
so D2 is not draw-based. It also matches at all three printed decimals.

`replay_checks.csv` rebuilds T630's numpy draw stream in stdlib (my own `PCG64` from T1010). It
gives chain means 1.271 and 1.018 and p95 1.419 and 1.135. All 90 decimal values that do not come
from the shuffle draws equal T630's at the printed digit. The shuffle stream is not replayed, and 18
of its 24 means and band ends differ in digits.

## How close B's call is

| Lang | Observed | p95 over 20 seeds of 1,000 draws | Seeds with observed above | Share of 20,000 draws at or above |
|---|---:|---|---:|---:|
| A | 1.178 | 1.405 to 1.428 | 0 of 20 | .847 |
| B | 1.113 | 1.112 to 1.130 | 1 of 20 | .071 |

One seed in 20 would have made B "above" and T630's reading "mixed". The pooled share is over .05,
so the call holds with more draws.

## Where the recount disagrees with the text

1. `t630.md` describes a 2,000-draw shuffle null, but its O/E divides by the exact within-page
   expectation. The two differ by under .002 at lag 2.
2. A "line opening" is the first glyph of the first word spelled only in a-z, not always of the
   line's first word. Lines with no such word are removed. Neither is stated.
3. The exploratory language-only chain reads B as above (1.113 against p95 1.110). My independent
   draws give p95 1.115, so "not above". The p95 itself is within tolerance. This is the one failing
   row in `checks.csv` (`results/t630/t630.md:38`). The replay reproduces T630's "True".

## Unstated steps

Every convention below is taken from the reviewed code (`t586_openings.py`, `t325_oddity_screen.py`,
`t130_133.py`, `t612_alternation.py`). Each row flips one step back to my blind choice and shows lag 2
as A / B. No flip changes a call.

| Step | Reviewed (judged) | Blind choice | Pairs | O/E | Chain p95 |
|---|---|---|---|---|---|
| none | | | 1089 / 1511 | 1.178 / 1.113 | 1.425 / 1.129 |
| Pages | `f<n>r/v` only, fRos skipped | every page with `$L` | 1089 / 1514 | 1.178 / 1.119 | 1.425 / 1.123 |
| Paragraph start | `<%>`, `@` marker or new page | `<%>` or new page | 1089 / 1516 | 1.178 / 1.109 | 1.425 / 1.124 |
| Paragraph end | `<$>` ignored | `<$>` closes | 1089 / 1511 | 1.178 / 1.113 | 1.425 / 1.129 |
| `<~>` | removed, words join | splits words | 1089 / 1511 | 1.178 / 1.113 | 1.425 / 1.129 |
| Line opening | first a-z-only word | first word | 1081 / 1507 | 1.221 / 1.105 | 1.443 / 1.143 |
| Line with no such word | removed with its paragraph mark | kept, no pair | 1089 / 1511 | 1.178 / 1.113 | 1.425 / 1.124 |
| `[x]` without colon | brackets removed | left in place | 1089 / 1511 | 1.178 / 1.113 | 1.425 / 1.129 |
| O/E denominator | exact expectation | mean of 2,000 shuffles | 1089 / 1511 | 1.179 / 1.111 | 1.425 / 1.129 |
| Chain row never seen | group's non-first lines | all group openings | 1089 / 1511 | 1.178 / 1.113 | 1.425 / 1.125 |
| 95th percentile | linear interpolation | order statistic | 1089 / 1511 | 1.178 / 1.113 | 1.426 / 1.130 |
| all flipped | | | 1079 / 1510 | 1.224 / 1.112 | 1.444 / 1.142 |

The report also leaves these unstated, and my blind choice already matched the code: glyph units,
first alternate reading, braces kept, commas split, P loci only, paragraph-first lines drawn from
paragraph-first openings, pooled sections, and each chain draw scored against its own exact
expectation.

## Blind pass

`blind.json`, pushed at f8d16578 before any reviewed code was opened: lag-2 pairs 1079 and 1510,
O/E 1.224 and 1.112, chain p95 1.444 and 1.142, neither above. It fails D1. This also shows the
exact check can fail.

## How independent

- Read before the blind pass: `t630.md`, T630's `plan.md` and `controls.md`, its task row, F713,
  issue #946 and #239 (body and closing comment).
- My handover notes from earlier recounts describe shared IVTFF loaders, and the glyph pattern came
  from them. The blind pass is not fully blind.
- No T630 script, `.json` or `.log` was imported, run or opened before the blind push. Scripts were
  read afterwards. No T630 `.json` or `.log` was opened at all.

## Not recounted

Planted and false-alarm controls, cycles, F325's paragraph-shuffle screen and the shuffle column of
`controls.md` section 4.

## Rerun

Python 3.10.0, stdlib, one process, below-normal priority. From the repo root:

```sh
python3 -I -B scripts/t1343_recount.py DL results/t1343     # ~1 min
python3 -I -B scripts/t1343_compare.py DL . results/t1343   # ~16 min
```

`DL` holds `ZL3b-n.txt`. Two runs gave byte-identical `blind.json`, `checks.csv`,
`replay_checks.csv`, `unstated.csv`, `judged.json` and stdout.
