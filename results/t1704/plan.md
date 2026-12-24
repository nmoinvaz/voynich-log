# T1704 plan: recount of T1653 (pooled run-length drift on the line)

Issue #1308. Written and pushed before any count. No decoding: positions of words are measured.

## What has been seen

The READMEs and plans of T1653, T1639 and T1607, T1639's twin lists with their mid-line line and token
counts, the T1600 plan, the T442b table and the T1600-series rows of tasks.csv. No t1653, t1639, t1607 or
t1600 script or JSON output has been opened.

## Deciding values and tolerances

"Exact" means equal at the last printed digit. SE is the binomial or sample standard error. A draw-based
value passes within 4 x sqrt(SE_target^2 + SE_own^2) plus half the last printed digit.

| # | Value | Target | Kind | Tolerance |
|---:|---|---:|---|---|
| 1 | GC2a lines | 3840 | count | exact |
| 2 | GC2a mid-line tokens | 27284 | count | exact |
| 3 | `e` twins, the list of T1639 | 12 | count | exact, same pairs and token counts |
| 4 | `i` twins, the list of T1639 | 9 | count | exact, same pairs and token counts |
| 5 | GC2a pooled D | +.0065 | exact | .00005 |
| 6 | GC2a `e` D | -.0011 | exact | .00005 |
| 7 | GC2a `i` D | +.0150 | exact | .00005 |
| 8 | IT2a pooled D | -.0002 | exact | .00005 |
| 9 | GC2a pooled p, 10,000 shuffles | .3745 | draw | about .0275 |
| 10 | Forecast share at +.035 | .9847 | draw | about .0070 |
| 11 | Planted copies passing, of 20 | 20 | draw, at 1 | pooled-share rule, about 4.4 copies if mine is 20 |
| 12 | Mean pooled D of planted copies | +.0349 | draw | 4 x sqrt(.0071^2/20 + SD_own^2/20) + .00005, about .0090 |

Pooled-share rule for row 11: pbar = (hits_target + hits_own + 1)/(20 + 20 + 2), SE =
sqrt(pbar(1 - pbar)/20) for each run, tolerance in copies = 20 x 4 x sqrt(2) x SE + .5.

Gates and call, also deciding: forecast at least .97; at least 18 of 20 planted copies pass; refuted if the
pooled p is above .05, supported if below .01, mixed otherwise.

## Verdict

`supported` if rows 1 to 12 pass, both gates come out met and the call is `refuted`. `refuted` if a
deciding row fails its tolerance; T1653 then stands as logged. `undecided` if a check cannot run. Every
other number is compared in checks.csv and does not decide.

## Method and choices for the blind run

- Loader written from the T1600 plan. Comments go, braces and apostrophes go (their letters stay),
  `[a:b]` reads `a`. GC2a is rendered one unit at a time with the pooled GC table; an `@nnn;` unit has no
  row, so it is unmapped and drops its word.
- Twins: both types with 30 or more mid-line tokens; the longer is the shorter with one `e` (`i`) added to
  an existing run.
- Null: within-line shuffles of mid-line words, drawn as positions for the twin words only, my own seeds
  (strings starting `1704:`), so the two runs are independent draws.
- Plant: T1600's move-and-swap rule with one probability per longer form. All forms bisected together, then
  `aiiin` again alone, as the T1653 README describes. A copy passes with p below .01 and D above 0.
- Python 3.14, standard library, `nice -n 10`, `-I -B`, one process.
