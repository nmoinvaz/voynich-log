# T1027 · Independent recount of T861

[Issue 630](https://github.com/nmoinvaz/voynich-log/issues/630) · [Plan](plan.md) ·
[Checks](checks.csv) · [Unstated steps](unstated.csv) · [Sweep](sweep.csv)

**Supported.** From T861's README, plan and the rule on #464, with ring and label definitions from
the T517, T527 and T542 plans, my own stdlib code rebuilt the 32 clocked rings, 363 label
positions, 8 unreadable, 16 removed edges, 347 eligible edges, 108 matches and the expectation
105.550324 (37304651/353430, the same fraction T861 prints). The exact upper tail is .3708 against
T861's sampled .3692 (+0.33 of its standard error).

| Quantity | T861 | Recount |
|---|---:|---:|
| Rings | 32 | 32 |
| Label positions | 363 | 363 |
| Unreadable | 8 | 8 |
| Edges removed | 16 | 16 |
| Eligible edges | 347 | 347 |
| Matches | 108 | 108 |
| Expectation | 105.550 | 105.550 (105.6 to 1 decimal) |
| O / E | 1.023 | 1.0232 |
| Upper tail, 9,999 draws | .3692 (NumPy PCG64) | .3713 (stdlib, seed 1027) |
| Upper tail, exact | n/a | .370788; P(X = 108) .060034 |

All 15 checks pass ([checks.csv](checks.csv)). No case fails, so no file:line is listed.

## Exact tail

T861's tail is a 9,999-draw estimate. I computed the tail exactly: for each ring a dynamic
program counts the distinct arrangements of its readable finals by number of matching eligible
edges (singleton finals share one placeholder class, since they never match; the closing edge is
handled by fixing the first slot's class). Ring counts sum to m!/prod c! in every ring, and the
program equals full enumeration on the 9 rings with m <= 8. The pooled null is the exact
convolution over 32 rings. Its mean equals the formula, 105.550324. T861's 9,999 stored draws
agree with it: mean 105.529 against 105.550 (z -0.35), variance 36.55 against 36.68, largest CDF
gap .0046 against a 95% limit of .0136.

## How independent

- Before the blind pass I read `results/t861/README.md` and `plan.md`, #464, and the plans of
  T517, T527 and T542 plus the bodies of #133, #143 and #158. T861 defers the ring set, the label
  cleaning and the clock angle to them, so the three documents named in the issue do not define
  a ring. This is wider than the issue lists.
- I did not open any `t861_*`, `t527_*`, `t542_*`, `t517_*` script, nor any `results/t861/*.csv`
  other than README.md and plan.md, until the blind pass was committed (`d5adf4f7`). The blind
  pass already matched every count.
- After it I read the reviewed code and tables. That changed no number. Every convention in
  [unstated.csv](unstated.csv) either agrees with the reviewed code or has no effect on the counts
  (ring-set rule form, 12:xx, tie order, whitespace, tokenizer, pages). Two toggles (bracket
  reading, unreadable definition) and the marker in the type key would move the counts, and my
  blind reading was the reviewed code's in each.
- Fitted after the blind pass, and so not independent: ring numbering. T861 numbers rings by
  page-name sort; I numbered by file order. 8 of 32 rings carry different numbers. I compare
  after sorting mine the same way. No count changes.
- The plan listed the checks, the 10 conventions to toggle, and the exact-tail option. Added
  after the plan: the whitespace toggle, the ring-numbering row, the comparison of T861's stored
  draws with the exact null (C10b) and the multi-letter-final count (C14).

## Unstated steps

| Step | Blind reading | Reviewed code | Effect if the other reading were taken |
|---|---|---|---|
| Ring set | same-type run, clock on every locus, 4 or more | new run at page or type change or `@` on an L type | none |
| Marker in type key | ignored | ignored (`@` on L starts a run) | 30 rings, 313 edges, 94 matches |
| `[a:b]` | takes a | takes a | 348 edges, 105 matches, E 107.191 |
| Unreadable | any character outside a-z | every word must match [a-z]+ | `?` and `@` only: 351 edges, 109 matches |
| Clock 12:xx | same as 00:xx | `(h % 12) * 30 + m * .5` | none |
| Ties | numeric locus number | `int(id.split('.')[1])` | none |
| Whitespace in a label | splits words | not split | none |
| Final glyph | cth ckh cph cfh ch sh, else a letter | `song_check.TOK` | none |
| Pages | all loci | pages with a header, includes fRos | none |

Full table with the plan status of each: [unstated.csv](unstated.csv).

## Where the text and the code disagree

- No readable label ends in a multi-letter glyph (0 of 355; no last word ends in h). The words
  "final EVA glyph" and "last letter" give the same table. The tokenizer choice is untested
  by this data.
- T861 says unreadable positions are "kept". The recount and the code agree. Bridging them would
  give 111 matches; dropping the closing edge, 97. Both differ from 108, so the check can fail.

## Reproduction

```sh
DL=C:/Users/nathan/Source/voynich-log/dl/ivtff
python3 -I -B scripts/t1027_recount.py $DL results/t1027
python3 -I -B scripts/t1027_recount.py $DL /path/to/second
python3 -I -B scripts/t1027_compare.py $DL . results/t1027 /path/to/second
```

Each run takes about 6 s at below-normal priority in one process. Two recount runs are
byte-identical (C13).
