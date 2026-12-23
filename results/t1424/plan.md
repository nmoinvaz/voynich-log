# T1424 plan: independent recount of T063

Written before any count. Committed and pushed before any check.

## Question

Do T063's four printed values and its "undecided" call follow from its stated rule?

## What has been read

- results/t063.md, results/t054.md, results/t045.md.
- tasks.csv rows T045, T054, T062, T063. findings.csv rows F048, F049, F055, F056.
- Issue #1027, and the closing comment of #1015 (T1412).
- results/t1412/README.md and unstated.csv at 41ac12d8. They disclose how T054's code and its
  loader read ZL3b. That is second-hand knowledge of reviewed imports.

No reviewed script or import has been read or run.

## Target values

| Group | Pages | rho | p |
|---|---:|---:|---:|
| Voynich A | 11 | -0.48 | .135 |
| Voynich B | 52 | -0.26 | .060 |

T063's row: one process if rho > .3 with p < .01 in both A and B; independent if |rho| < .1.

## Stages

1. Blind pass: own code, stated rule, the choices below. Output blind.txt, committed.
2. Read the reviewed code. Fill the unstated-steps table with each convention taken from it.
3. Judge under those conventions. Run twice and compare bytes.

## Blind choices

- ZL3b-n.txt, paragraph loci, one page per folio header, language from $L.
- Words split at `.` and `,`. First of `[a:b]`. Letters inside `{}` deleted, as when T063 was
  logged. `<...>` removed. Words with `?` or an apostrophe dropped.
- A page counts if it has 150 words or more.
- Relative excess: share of the page's words with a word at edit distance 1 (EVA letters) among
  the 10 before it on the page, less the mean share over 5 word shuffles of the page.
- Edge MI excess: MI between the last letter of a word and the first letter of the next, over
  consecutive words of the page, less its mean over 5 word shuffles of the page.
- rho: Spearman with average ranks. p: two-sided, 2,000 permutations, (hits + 1) / 2001.
- Probability comparisons in integers or fractions; only the MI is floating point.

## Deciding rows and tolerances

| Row | Value | Match if |
|---|---|---|
| 1 | A pages | exactly 11 |
| 2 | B pages | exactly 52 |
| 3 | A rho | within .005 of -.48 |
| 4 | B rho | within .005 of -.26 |
| 5 | A p | within .0437 of .135 |
| 6 | B p | within .0305 of .060 |
| 7 | call | undecided under T063's row |

- Rows 3 to 6 are judged under the reviewed code's conventions, seeds and draw order included,
  wherever the report and row leave them unstated.
- Rows 5 and 6: 4 * sqrt(2) * sqrt(p(1-p)/2000) + .0005, with p the target value.
  If the code ran another draw count n, use 4 * sqrt(SE(n)^2 + SE(2000)^2) + .0005.
  At 0, 1 or the floor, use the pooled form in the issue's rule.
- Fallback, only if the code's draw order cannot be replayed (it is not repeatable from its seeds):
  rows 3 and 4 become draw-based. Match if within 4 * sqrt(2) * SD + .005, where SD is the standard
  deviation of rho over 200 own-seed replicates at the code's shuffle count. Rows 5 and 6 then use
  the SD of p over the same replicates in place of the binomial SE.

supported if all seven rows match. refuted if one fails, with the concrete case. undecided if a
check cannot run.

## Reported, not deciding

- 200 own-seed replicates of rho, p and the call: mean, SD, range, and how often each printed
  value recurs.
- The committed loader's values beside the logged-era loader's.
- One-step variants of unstated conventions. These are exploratory.

## Limits

One process, below-normal priority, Python 3.10 standard library, no subagents, no decoding.
