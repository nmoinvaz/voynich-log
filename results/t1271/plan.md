# T1271 plan: independent recount of T765 (issue #874)

Frozen before any count. Solver tree at 73d38a1c (built; not used). Python 3.10 standard
library, one process, below-normal priority. No decoding.

## Read so far

results/t765/ plan.md, README.md, t765.md and F857. For terms the plan cites: results/t658/plan.md
(the 12 classes), results/t328.md and results/t343.md. The F853, F905, F921 and F1183 ledger rows
came up in the same search. No T765 script, log or JSON has been opened, and no upstream script.

## Rebuild

- Pairs: consecutive lines of one paragraph on one page. The lower line does not start a paragraph,
  the upper line does not end one. A and B by `$L`, ZL3b-n and IT2a-n from `dl/ivtff`.
- Spearman of the two opener glyph lengths, tied ranks averaged within the section.
- Null: lower openers exchanged within page and lower first-glyph class. Draws come from my own
  seeds, not the reviewed ones. Doubled ranks make every "at or above the observed" test an integer
  comparison. p = (1 + hits) / (1 + draws), 40,000 draws.
- Interval: whole-page bootstrap, 20 batches of 2,000 draws, percentiles 2.5 and 97.5 of the excess.
- Gate: one plant adds .05 to a fresh exchange by swaps within strata that only raise it.
  My per-copy detection rate q comes from 2,000 copies; false alarms likewise.
- Second glyph: pairs with a one-glyph opener left out. Same class O and E, p from the exact
  distribution of O under the exchange (no draws).

## Blind parse conventions (first pass)

Pages f<n>r/v, P loci. `<!..>` comments and `<..>` tags removed, `<->` and `<~>` split words as `.`
and `,` do, `[a:b]` reads a. Words holding anything but a-z are dropped; the opener is the first
kept word. Paragraphs run from `<%>` to `<$>`. Glyphs: ch, sh, cth, ckh, cph, cfh are one each,
every other letter one. Classes as T658's plan lists them. A movable pair has a different lower
length in its stratum. A page drawn twice by the bootstrap counts as two pages.

Where the published counts differ, I read the reviewed code after the first pass is pushed, take
its convention, list it in the unstated-steps table and judge the numbers under it.

## Matching

- Exact values (pairs, pages, movable pairs, Spearman, exact null mean, excess, highest possible,
  same-class count, expected, O/E): equal at the printed number of decimals.
- Draw-based values: |published - mine| <= 3 SE + half the last printed digit. SE is the Monte Carlo
  error of the published estimate, evaluated from my own draws:

| Value | Mine | SE |
|---|---|---|
| p (length) | 40,000 draws | sqrt(p(1-p)/10000) |
| p (same class) | exact | sqrt(p(1-p)/10000) |
| interval bound | mean of 20 batch bounds | SD of the 20 batch bounds |
| detected of 20 | 20q | sqrt(20 q(1-q)) |
| false alarms of 20 | 20a | sqrt(20 a(1-a)) |
| null SD | 40,000 draws | s / sqrt(2 x 10000) |
| excess needed | 95th percentile less exact mean, 40,000 draws | sqrt(.05 x .95 / 10000) / density |

The density at the 95th percentile is .02 / (q96 - q94) of my draws.
"About +.029" and other README roundings are judged by the t765.md table they summarize.

## Rows that decide

All in ZL3b and IT2a, A and B:

1. Main test table: pairs, movable pairs, Spearman, null mean, excess, both interval bounds, p.
2. Gate table: pairs, pages, movable pairs, null mean, null SD, excess needed, highest possible,
   detected, false alarms.
3. ZL3b B same second-glyph class: pairs, same, expected, O/E, p (named in the hypothesis).
4. The calls that follow: ZL3b "first glyph only", IT2a "mixed", gate passed.

supported: every deciding value matches. refuted: one fails under the reviewed code's convention,
with the case named. undecided: a check cannot run.

Beside, reported and not deciding (tables outside the issue's rule): page held only, both classes
held, words as written, the other second-glyph rows, mutual information, README shares.

## Checks

A toy fixture for pairs, ranks and exact mean; a negative control in the comparison (a perturbed
published value must fail); each observed correlation recomputed by a second formula; two runs
byte-identical.
