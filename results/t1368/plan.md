# T1368 plan: independent recount of T185 (herbal drift at quire boundaries)

Issue 971. Runner: surface-laptop-4, Python 3.10 standard library, one process, below-normal priority.
Written and committed before any check of the logged values.

## Reviewed values (the target)

Source: results/t184_192.md lines 7 to 12, task row T185 in tasks.csv, finding F187 in findings.csv. Nothing else
was read. T185's script (t184_192.py) and its imports were not opened, imported or run.

| Value | Target |
|---|---|
| Pages | 51 |
| Quires | 9 |
| Different-quire minus same-quire word JS, page pairs 1 to 6 pages apart, matched by distance | +0.0136 |
| Null mean over 200 cyclic shifts of the quire labels | -0.0002 |
| p | 0.025 |
| Call | undecided (p short of the 0.01 bar of the task row) |

## Rule as I read it

1. Data: ZL3b-n.txt, herbal pages ($I=H) of Currier language A ($L=A), in file (folio) order. Quire = $Q of the page header.
2. Per page: word type counts. JS = Jensen-Shannon divergence between two pages' word distributions, in bits.
3. Pairs: every pair of pages 1 to 6 places apart in the page order.
4. Matched by distance: for each distance d, mean JS of different-quire pairs minus mean JS of same-quire pairs. Statistic = the mean of those six differences.
5. Null: the quire label sequence moved as a block by a random cyclic shift, 200 draws in T185. Statistic recomputed per shift.
6. p = share of null statistics at or above the observed one.

## Scoping done before this plan (not checks)

Counting the headers only: ZL3b has 95 herbal pages with $L=A, in 9 quires (A B C D E F G O Q). The target says 51 pages in
9 quires, so the page selection is unstated and 95 is not 51. Pages with at least 80 whitespace-split words number 52, which is
a hint only. No JS was computed before this commit.

## Unstated steps (to be taken from the reviewed code after the blind pass and listed in unstated.csv)

- Page selection that gives 51 pages (the largest gap)
- IVTFF word reader: split characters, `<...>` tags and `<!...>` comments, `{...}` letters, `[a:b]` readings, `@NNN;` glyphs, `<->` gaps
- JS log base (2 assumed), no smoothing
- Equal weight per distance (assumed) or pair-weighted
- Shift set: 0..n-1 or 1..n-1; p with or without the +1
- Page order for the pairs (file order assumed; pages such as f..r2 sit where the file puts them)
- Quire labels of pages with no $Q

Fitted conventions are listed in the README as fitted, not as independent confirmation. If the values reproduce only under the
loader as it ran when T185 was logged (2026-12-18, letters inside {...} deleted, before T796 kept them), that reading judges, and the
committed loader's values go beside it.

## Tolerances (fixed now)

- Exact values (pages, quires, observed difference): match when the value rounds to the printed digits. The observed difference
  must round to +0.0136, that is lie in [0.01355, 0.01365).
- Judged null: own run of 20000 draws (random.Random, fixed seed string `t1368:null`), shifts 0..n-1 drawn uniformly. The exact null over
  all n cyclic shifts is computed and reported beside it. The shifted-statistic SD gives SE_own = SD/sqrt(20000);
  SE_target = SE_own * sqrt(20000/200) = 10 * SE_own.
- Null mean matches when |own - (-0.0002)| <= 4*sqrt(SE_target^2 + SE_own^2) + 0.00005.
- p: SE_target = sqrt(p_t(1-p_t)/200) with p_t = 0.025, SE_own = sqrt(p_o(1-p_o)/20000). Matches when
  |p_o - 0.025| <= 4*sqrt(SE_t^2 + SE_o^2) + 0.0005. If p_o is at 0 or 1, or at the floor 1/(draws+1), in either run, SE comes
  from the pooled value pbar = (hits_t + hits_o + 1)/(200 + 20000 + 2), with hits_t = 5 (0.025 x 200).
- Call: undecided if the reproduced p exceeds 0.01 (the task row bar). It follows if p_o > 0.01.

## Deciding rows

pages, quires, observed difference, null mean, p, the call. All six must match for "supported". One failing row, with a concrete
case, gives "refuted". A check that cannot run gives "undecided".

## Outputs

- scripts/t1368_recount.py, scripts/t1368_compare.py (negative control: shuffled quire labels must not reproduce the observed value)
- results/t1368/{plan.md, checks.csv, unstated.csv, README.md}
- checks.csv lists every failing case as file:line. Two runs are byte-identical.

## Environment

- Python version recorded in the README.
- Solver: `git log -1 --format=%h -- solver` = 73d38a1c on origin/main 116e9dc1. Stdlib-only task: the solver is not used and not rebuilt
  (built binary from 73d38a1c is already present in the main checkout).
- Data: voynich-log/dl/ivtff/ZL3b-n.txt, passed as ../../voynich-log/dl/ivtff from the worktree.
