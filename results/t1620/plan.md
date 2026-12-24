# T1620 plan: do v101 letterform variants drift along the line?

Issue #1223. A new test, not a recount. Positions of words are measured; nothing is decoded.

Written and pushed before any value it judges. Only counts have been looked at so far
([families.md](families.md), commit `0ed37cfc`). "Choice" marks a step the issue leaves open.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/t744_gc/voyn_101.txt` | `f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

## Loader and alignment

- Choice: the v101 codes are read from GC2a, which is Claston's file in IVTFF form, one paragraph locus
  per line. `voyn_101.txt` only checks it. Every one of the 3,842 lines has its code string in that
  file, 3,819 under the same page tag and 23 under a rosette or joint-panel tag.
- As T1600 and T1607: loci with locator `@` or `+` and a type starting `P`; words split at `.`, `,`,
  `<->` and `<~>`; `[a:b]` reads `a`; braces, comments and apostrophes are removed; a word with `?` or an
  unmapped code is dropped before positions are counted; a line needs 4 kept words.
- The EVA rendering is T442's pooled v101 table (`GC`), the one T852 tested and T930 used, one code at
  a time.
- Choice: words holding `!` are kept. `!` is a v101 `sh` shape, not a doubt mark. T1607 dropped them,
  which gives 3,840 lines and 27,284 mid-line words, its logged counts.
- Rightwardness of a word: index / (words - 1). Mid-line: neither first nor last.

## Families and variants

- A family is every code the table renders to one EVA value. A variant needs 100 or more mid-line uses.
  A family needs two or more variants. Codes under 100 are left out, not pooled.
- Six families: `d` (7, 8), `f` (f, u), `o` (A, o), `p` (g, j), `sh` (2, 3, 5), `y` (`(`, 9).
- No final `n` or `m` family exists under this rule. Only `N` renders to `n`, and `m` has `p` (231) and
  `Q` (6). The plain gallows `k` has `h` (7,148) and `W` (56), and `t` has `k` alone. So of the gallows
  only `p` and `f` have two variants.

## Twins and statistic

- Choice: the unit is one glyph, not one word. A twin stratum is an EVA word type and the place of the
  glyph among that family's glyphs in the word (first, second, ...). Only strata holding two or more of
  the variants enter.
- For variant v, U(v) is the sum over its twin tokens of rightwardness minus the mean rightwardness of
  the token's stratum, and n(v) is its number of twin tokens. The family statistic is
  S = sum of U(v)^2 / n(v), divided by the total of n(v): the token-weighted mean square of the variants'
  within-type mean rightwardness.
- With two variants S rises with the absolute difference, so it is the two-sided test of the difference.
  Reported with it: that difference (first code minus second), word types weighted by
  n(A) n(B) / (n(A) + n(B)). Choice: not T1607's n(A) + n(B), which would give a type with one rare
  token and hundreds of common ones a large weight here.

## Null

1,000 shuffles of mid-line words within each line, first and last words fixed, one
`random.Random(1620)` stream shared by all families. The 99th percentile is the 990th smallest S.
p = (1 + shuffles at or above S) / 1001.

## Positive control, scored first

- 20 planted and 20 unplanted shuffled copies per family, each copy seeded with its own string
  `1620:<arm>:<family>:<k>`.
- Choice: the planted variant is the one with the fewest twin tokens. It only matters for `sh`, where
  it is the hardest of the three.
- Choice: the plant adds .03 to the rightwardness of every twin token of that variant after the shuffle.
  It is the shift the rule names, with no calibration. Some shifted tokens pass the last mid-line place,
  which the statistic does not mind.
- A copy passes when S is strictly above the family's null 99th percentile.
- A family is decidable with at least 18 of 20 planted copies passing and at most 1 of 20 unplanted.
  Otherwise it gets no S, p or verdict on the manuscript.

A family passing the control shows that the test sees a .03 shift at the .01 level taken one family at
a time. The verdict's Holm bar is stricter, so power there is lower.

## Verdict

- Holm's step-down at .01 across the decidable families.
- `undecided` with fewer than 2 decidable families. This comes first: a single decidable family that
  passes does not make the verdict `supported`.
- Otherwise `supported` if at least one passes, `refuted` if none does.
- Choice: the rule has no overall `control-failed`. A family that fails its control is listed as not
  decidable.

## Reported, not deciding

Per family and variant, over all lines and by Currier language (`$L`) and hand (`$H`): mid-line tokens,
mean rightwardness, twin tokens, within-type mean, and the difference for two-variant families. These
are given for undecidable families too, as the issue asks, with no test on them.

Davis's hand markers: the issue names the gallows' loops and the end stroke of a final `n` or `m`. The
paper was not read here, so the report names no more than that.

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, one process.

```
python3.14 -I -B scripts/t1620.py check
python3.14 -I -B scripts/t1620.py list    <dl>
python3.14 -I -B scripts/t1620.py control <dl>
python3.14 -I -B scripts/t1620.py score   <dl>
bash scripts/t1620_repeat.sh <dl> <scratch>
```

The control is committed before `score`. All three outputs are then made again, and again under
`PYTHONHASHSEED` 0 to 4, and compared byte for byte.
