# T1706 plan: independent recount of T1686

Issue #1310. Written and pushed before any count of the recount.

## Seen before writing

The T1686 and T1679 README.md and plan.md, the T1630 plan and README (from its branch), the T1639
twin list, the T1663 and T1600 plans, the T1630, T1679, T1686 and T1706 task rows, the issue, and the
layout of `dl/ivtff/IT2a-n.txt` (first lines, character and locus-type tallies). The T1686 report
prints every target value, so the recount is blind to code and JSON outputs, not to targets. No t1686,
t1679, t1630, t1663 or t1639 script or JSON output is opened before the blind counts are pushed.

## Deciding rows

These are the values the T1706 hypothesis names. All are `IT2a` except row 12.

| Row | Value | Target | Kind | Tolerance |
|---|---|---|---|---|
| 1 | pages in the pooled rho | 53 | count | exact |
| 2 | pooled Spearman rho | .239 | exact statistic | .0005 |
| 3 | within language x section null mean | .282 | draw, 10,000 | 4 SE of difference + .0005, SE = null sd / 100 |
| 4 | two-sided p | .614 | draw, 10,000 | 4 SE of difference + .0005, SE = 2 sqrt(q(1-q)/n), q the smaller tail |
| 5 | forecast copies with p < .01 | 1000 of 1000 | draw, 1,000 | pooled-share rule, in copies, + .5 |
| 6 | forecast gate (at least 970) | pass | gate | same outcome, or within row 5 of the bar |
| 7 | control copies with p < .01 | 20 of 20 | draw, 20 | pooled-share rule, in copies, + .5 |
| 8 | control gate (at least 18) | pass | gate | same outcome, or within row 7 of the bar |
| 9 | null arm copies with p < .01 | 0 of 20 | draw, 20 | pooled-share rule, in copies, + .5 |
| 10 | `e` score two-sided p | .650 | draw, 10,000 | as row 4 |
| 11 | `i` score two-sided p | .252 | draw, 10,000 | as row 4 |
| 12 | `GC2a` forecast copies with p < .01, and its failed gate | 264 of 1000 | draw, 1,000 | 4 SE of difference in copies + .5 |
| 13 | call | refuted | call | same |

Pooled-share rule: `pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2)`, each SE being
`sqrt(pbar (1 - pbar) / n)`, the difference SE being the root of the sum of squares.

Draw counts are those the plans state. If the code, read after the blind push, ran other counts, the
tolerance is recomputed with them and both are reported.

Row 12 needs the v101 rendering table, which is outside the blind reading list. It is computed after
the blind push and is marked not blind. Rows 1 to 11 and 13 go into `blind.csv`.

## Checked, not deciding

Loader checks against T1639 (3,833 lines, 25,726 mid-line tokens, per-word mid-line counts) and the
T1679 and T1686 reports (177 cells on 109 pages, 53 pages under summed V 4, 1 under 4 full lines, 55
scored, 2 in language A), the other numbers in the T1686 report, and the `GC2a` forecast with no
language minimum.

## Verdict

supported if every deciding row is within tolerance, the gates come out the same and the call follows.
refuted if a deciding row fails, with a concrete case. undecided if a check cannot run.

## Choices where the reports leave a step open (blind pass)

* Forecast standardization: mean and population standard deviation over all scored pages, both
  languages.
* Planted redeal: one Bernoulli per token with odds `K/(N-K)` times `exp(.6 s)`, redrawn until `K`.
* Permutations: languages and sections in sorted order, pages in file order.
