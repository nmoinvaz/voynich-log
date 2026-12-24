# T1723 plan: recount of T555's two-way chart

Written before any count.

## Deciding values (medians over five seeds, as printed in results/t555/t555.md)

| Id | Value | Target |
|---|---|---:|
| D1 | Word-pair MI excess, A k 0 | +0.010 |
| D2 | Word-pair MI excess, A k .5 | +0.018 |
| D3 | Word-pair MI excess, A k .75 | +0.037 |
| D4 | Word-pair MI excess, A k 1 | +0.058 |
| D5 | Edge excess, A k 1 | +0.139 |
| D6 | Near-repeat excess, A k 1 | +25.8% |
| D7 | Median misses, A k 1 | 1 |
| D8 | Median misses, B k 1 | 2 |
| D9 | Word-pair MI excess, B k .75 (B's best k) | +0.072 |
| D10 | Drift missed, A k 1 | 5 of 5 |
| D11 | Voynich A word-pair MI excess | +0.060 |
| D12 | Voynich A edge excess | +0.138 |
| D13 | Voynich A near-repeat excess | +24.9% |

A k .25 MI (+0.012), the rest of both grids, gates, followed shares and token counts are compared and reported, not deciding.

## Gates and call that must follow

- Controls 1 to 4 of the T555 plan pass.
- k chosen on A is 1; some k has A's MI and edge both within 25%.
- At k 1: MI, edge and near-repeats within 25%, misses <= 2 on A and <= 3 on B. Call: favored.

## Tolerance

- The target states its seeds. A rebuild that draws the same streams must match every value to half its last printed digit.
  Counts and medians of misses are exact.
- Where my draw stream differs from the target's for a value (shuffle excess, permutation p): |mine - target| <=
  4 sqrt(SE_t^2 + SE_o^2) + half the last digit. SE of a shuffle excess is the shuffle sd / sqrt(n) of the median seed, n the
  count the target's code runs. SE of a p or share is binomial; at 0, 1 or the floor it comes from the pooled value.
- A value that depends on set or dict order is run under PYTHONHASHSEED 0 to 4 and judged by the spread.

## Order

1. Blind: only results/t555, results/t513 and the two task rows. Check the reported arithmetic (band marks, percentages,
   choice of k, call). Commit and push blind.csv.
2. Then read the reviewed code, write an independent pipeline that imports none of it, and take its conventions for unstated
   steps (unstated.csv).
3. Positive control first: my k 0 texts and link-off k 1 texts against the committed T501, T510 texts; then my grid texts
   against T555's committed texts. Any control failure: no score on the manuscript, verdict undecided.
4. Score, compare (checks.csv), run twice and cmp.

## Verdict mapping

supported: every deciding value matches and the gates and call follow. refuted: one fails, with a concrete case.
undecided: a check cannot run.
