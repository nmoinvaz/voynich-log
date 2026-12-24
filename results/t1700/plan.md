# T1700 plan: recount of T1680

Issue #1304. Written and pushed before any count. Python 3.14 standard library, one process at a time,
`nice -n 10`. The issue names another runner and Python 3.10; this recount was assigned to a Mac.

## Seen before writing

* The issue; `README.md` and `plan.md` of T1680, T1675 and T1663; `results/t1600/plan.md`; the T1680,
  T1675 and T1663 rows of `tasks.csv`. These hold the target values.
* `results/t1607/plan.md`, `README.md` and the head of `pairs.json` (the twin list T1680 names).
* `scripts/t442_load.py`, `scripts/t442_ivtff.py` and the head of `results/t442/t442b_tables.json`.
* The first lines of the IT2a and GC2a files.
* No T1680, T1675, T1663 or T1600 script or JSON output.

## Deciding values (`IT2a`, named order t/k, ch/sh, o/qo)

| Value | Target | Kind | Tolerance |
|---|---:|---|---|
| Pages shared by ch/sh and o/qo | 21 | count | exact |
| Pages shared by ch/sh and t/k | 73 | count | exact |
| Pages shared by o/qo and t/k | 21 | count | exact |
| r, ch/sh and o/qo | -.154 | exact | same to 3 decimals |
| r, ch/sh and t/k | +.019 | exact | same to 3 decimals |
| r, o/qo and t/k | +.184 | exact | same to 3 decimals |
| Mean r | .016 | exact | same to 3 decimals |
| p of the mean r | .400 | draw | 4 SE of the difference + .0005 (about .028 at 10,000 draws each) |
| Forecast, planted copies with p below .01, of 1,000 | 997 | draw | 4 SE of the difference + .5 copy (about 10) |
| Positive control, of 20 | 20 | draw, at 1 | pooled share, 4 SE + .5 copy (about 4) |
| Null arm, of 20 | 1 | draw | 4 SE of the difference + .5 copy (about 6) |

SE of the difference is `sqrt(p_t (1 - p_t) / n_t + p_o (1 - p_o) / n_o)`. Where a share or p is at
0, 1 or the floor `1/(draws+1)` in either run, both SEs use
`pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2)`. `n_t` is the draw count the target's code ran.

The null arm has no bar in T1680. It is judged here because the issue's hypothesis states it.

## Gates and call

Forecast passes at 970 or more. Control passes at 18 or more. Two pairs must share at least 3 pages.
The call is supported if p < .01, refuted if p > .05, else mixed.

* **supported** (recount): every row above matches and the gates and call follow.
* **refuted**: any row fails.
* **undecided**: a check cannot run.

## Choices for the blind run

* Loader: T1600's written rule. Braces are removed and their contents kept. `fRos` is in.
* Twins: rebuilt from `GC2a`, then compared with `results/t1607/pairs.json`.
* Permutation pool of a pair: every page with a score in that pair, entered or not. The entered-only
  pool is run beside it.
* Planted copy: one normal draw per page that has a twin token; one Bernoulli per token at odds
  `K / (N - K) x exp(theta)`, redrawn until the total is `K`.
* Both shared-word orders are computed. The named order decides, as T1680's plan says.

After the blind values are pushed, the target's code is read. Where a step is unstated, its convention
is then used for judging, and both numbers are reported.
