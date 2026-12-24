# T1730 plan: independent recount of T1716 (glyph-pair twins leaning together)

Issue #1336. Review, not a new test. Python standard library only, Python 3.13, `nice -n 10`, at most
4 processes. Written before any count or value it judges.

## What has been read

* `results/t1716`, `t1712`, `t1663`: `README.md` and `plan.md` only, and the T1730, T1716, T1712 and
  T1663 rows of `tasks.csv`.
* `results/t1607/pairs.json` (the twin lists, an input named by T1663's plan), and its
  `pairs.md`, for the GC2a line and token counts it prints (3,840 lines, 27,284 mid-line tokens).
* No `t1716*`, `t1712*`, `t1663*` script, no `*.json` result of those three tasks, and no `t1600`
  or `t442` script, before the counts are saved.
* The raw IT2a and GC2a files were opened to see the line format and the characters present.

## Method (rebuilt from the reports)

* Loader: header `<fNN> <! ... $L= $I= $H= >` gives page, language, section, hand. Lines with locator
  `@` or `+` and type starting `P` are kept. Inline `<...>` tags are removed. Words are cut at `.`.
  Words with `?` or `!` are dropped. Lines with 4 or more words are kept. Mid-line tokens are not
  first or last.
* Twins: the GC2a lists of `results/t1607/pairs.json` (19 ch/sh, 23 o/qo, 25 t/k), for both files.
* Stratum: language x pair x twin x fifth of the line (`5*i//(n-1)`). Cell: page, pair, twin. `O`,
  `E = sum n K/N`, `V = sum n(N-n)K(N-K)/(N^2(N-1))`. A cell enters if summed `V >= 1` (exact fractions).
  `z = (O-E)/sqrt(V)`.
* Statistic: mean over pages and pairs of `z_j z_k` over unordered pairs of distinct twins of one pair.
* Null: 10,000 draws; the `z` of one twin within one language are permuted among that twin's cells
  (all of them, including those in no product); one-sided `p = (1+hits)/(draws+1)`, slack 1e-9.
  Run by sampling, for each twin and language, as many values as the twin has cells in products, which
  is the restriction of a uniform permutation.
* Within section and hand: same, with `z` permuted among pages of one section (`$I`), hand (`$H`)
  and language. Exact null mean `sum_e m_j m_k / E` is also computed (m = stratum mean of `z`).
* Planted copies: within each stratum the labels are redealt, odds of A times `exp(lean)`, by
  Bernoulli draws redrawn until the total is `K`. Independent: lean per page, pair, twin, N(0, .6).
  Shared: lean per page and pair, +/-.6 by a fair coin, for every twin of the pair on the page.
* Gates, from the task row: calibration 20 independent copies (at most 1 with p < .01), forecast
  1,000 shared copies (at least 970), control 20 shared copies (at least 18). My own seeds are not
  the target's.
* Draw counts of my own: observed null 10,000. Calibration and control copies 10,000 draws each.
  Forecast copies 1,000 draws each (floor .001, below .01), a cost choice. Size test (not deciding):
  1,000 independent copies, 1,000 draws each.

## Order

1. `cells` (tokens and `V`, no `O`, `E`, `K`) -> `cells_IT2a.json`; saved first.
2. `calibration`, `forecast`, `control`, each saved before the next. A failed gate stops scoring.
3. `score`, then the same for GC2a (exploratory order: after IT2a).
4. `blind.csv` written. Only then are the reviewed scripts read.

## Tolerances (fixed now)

* Exact values (line and token counts, cell counts, twin-pair counts, mean products, exact null
  means, O/E, z): equal when rounded to the printed digits.
* Draw-based values: pass if `|own - target| <= 4*sqrt(SE_t^2 + SE_o^2) + half a unit of the last
  printed digit`. Target draws taken as 10,000 until the code is read.
  * Null q99: `SE = sqrt(.0099/N) * sigma / phi(2.3263)`, `phi(2.3263) = .02665`, sigma = null SD
    (mine). Same SE for target and mine.
  * Null max: Gumbel SD `1.2825 * sigma / sqrt(2 ln N)`, same for both.
  * Null mean from draws (within section and hand): target SE `sigma / sqrt(N)`; mine is exact (SE 0).
  * p at 0, 1 or the floor in either run: SE from the pooled value, `pbar = (hits_t + hits_o + 1) /
    (n_t + n_o + 2)`, `SE = sqrt(pbar (1 - pbar) / n)` for each run.
  * Gate counts (calibration, forecast, control): proportions with the pooled SE above, slack `.5/n`.
    The gate outcome (pass or fail by the bar) must also equal the target's.
* Order or hash dependence: exact outputs are produced under `PYTHONHASHSEED` 0 to 4 and must be
  byte-identical. Draws use my own `random.Random` seeds, so they match the target in distribution,
  not by value.

## Deciding rows (IT2a unless stated)

1. Loader checks: T1663's 311 cells on 148 pages (132, 89, 90 by pair), mean z-squared 3.544 (V >= 2),
   9,642 mid-line twin tokens of which 4,450 in two pairs, 233 cells with section and hand held.
2. Twin pairs 1,413 (200, 711, 502; A 13, B 1,400), mean product .413 (.470, .564, .176, A .743,
   B .410).
3. p of the mean product (floor), null q99 .109 and null max .216.
4. Calibration 0 of 20, forecast 1000 of 1000, control 20 of 20, with outcomes.
5. Within section and hand: null mean .191, p .0001.
6. GC2a: twin pairs 1,618 and mean product .411, its gates, if its rendering can be rebuilt.

Not deciding: per-group p, the size-of-test row, the section and hand rows of GC2a, null q99 and max
for GC2a, the observed-versus-planted remark.

## Verdict rule

supported: every deciding value is within tolerance and the gate outcomes and the call (p < .01,
supported) follow. refuted: a deciding value fails, with the case. undecided: a check cannot run
(GC2a rendering unrebuildable, or a loader convention that no stated number settles).

If IT2a values reproduce only under another reading of an unstated step, that reading is listed in the
unstated-steps table, with the committed convention's values beside it. A choice made after seeing a
value is labeled exploratory.
