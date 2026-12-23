# T1304 · Recount of T680, fixed before any count

Issue #907. Solver at 73d38a1c (built, unused: Python only). Python 3.10.0 standard library,
`-I -B`, one process, below-normal priority. No decoding.

## Order

1. Blind pass from `results/t680/{plan,README,tables,center}.md`, F765, F452's ledger row and
   the IVTFF files only. Commit and push it.
2. Then read T680's and T418's scripts and the write-ups and scripts they rest on (T667, T637,
   T442, T418d2), and #283's comments. Re-implement, import nothing, run none of them.
3. Each convention taken then goes in the unstated-steps table. It is fitted, not an
   independent confirmation. The verdict is judged under those conventions.

Already seen: the five sources above, F452's and F765's rows, issue search titles,
and the first lines of GC2a-n.txt.

## Blind-pass guesses

- Paragraph loci are type P on `f<number>` pages. Words split on `.` and `,`; `<->`, `<~>` gaps
  are not counted; `[a:b]` takes `a`; a word with `?` is unreadable and is never bridged.
- Lines need four readable words; `<$>` marks a paragraph end; language is the page's `$L`.
- GC glyph classes come from my own majority map of GC word-final characters onto ZL
  word-final letters, on loci with equal word counts.

## Deciding rows

Exact, GC2a continuing A and B unless named:

| Row | Value | Must be |
|---|---|---|
| E1 | GC2a text commas; in paragraph loci | 2459; 2242 |
| E2 | Last-gap table by class (marked, plain, target and other) | as in tables.md |
| E3 | Last-gap OR (pooled, A, B), 6 decimals | 1.334566, 1.082173, 1.549551 |
| E4 | One-earlier OR, 6 decimals | 0.818225 |
| E5 | T418d2 selection: gaps, strata, four cells | 19465, 7167, 345, 2309, 987, 13206 |
| E6 | Its crude and adjusted OR, 6 decimals | 1.999168, 2.239800 |
| E7 | ZL3b continuing last-gap OR, new definition | 2.324084 |
| E8 | Label under the registered rule | undecided |

Draw-based, GC2a continuing A and B, 10,000 exchanges from `Random(1304)` per comparison:

| Row | Value | Filed | Tolerance (3 Monte Carlo standard errors from my draws) |
|---|---|---:|---|
| D1 | Last-gap null mean | 0.797397 | 3·sd/√10000 |
| D2 | Last-gap 2.5% point | 0.653780 | 3·half the spread between order statistics ±√(N·q(1−q)) ranks |
| D3 | Last-gap 97.5% point | 0.953078 | as D2 |
| D4 | Last-gap upper p | 0.000100 | 3·√(p(1−p)/10000), p = (k+1)/10001 |
| D5 | One-earlier upper p | 0.520448 | as D4 |

The tolerance is one estimator's error, as the issue words it, though both numbers are sampled.

supported if E1 to E8 and D1 to D5 all match. refuted if one fails under the reviewed
convention, with a concrete case. undecided if a check cannot run.

## Reported beside, not deciding

- The exact null: under exchange the three class totals of marked target gaps are independent
  Poisson-binomials, so the mean, the two points and the upper p of the odds ratio are
  computable without draws.
- A replay of the filed draw stream, the other rows of tables.md and center.md, and toggles
  of each adopted convention.
- Not rebuilt: the 20 planted controls, which the issue's rule does not list.
