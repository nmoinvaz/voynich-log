# T1685 plan: does an independent recount reproduce T1630's page-end squeeze test?

Written before any glyph or line count. Source of rules: `results/t1630/README.md`, `results/t1630/plan.md` and the T1630 and T1685 task rows. No t1630 script was opened, imported or run, and none is supplied in `scripts/`. `git log -1 --format=%h -- solver` gives 0c50538; the solver is not used.

## Question

A copyist fitting an exemplar's page onto his own page runs short of room near the foot and writes more glyphs on the last lines. Does a second reader, building the loader, eligible pages, glyph counts, statistic, null and planted control from T1630's stated rule only, get the logged values?

Favors reproduction: every deciding value below matches within its tolerance and the control gates and the call (refuted) follow. Refutes: one deciding value fails; the failing case is named by file and line. Undecided: a check cannot run. The evidence can deliver both outcomes: the line counts and D are deterministic and can differ.

## Loader (rebuilt from the T1630 plan)

IT2a only decides. Page header `<fNN> <! ... $L=. $I=. ...>`. Locus `<fNN.k,FTT>`; paragraph line = type letter `P`. Text: delete `<...>`; words split at `.` and `,`; glyph = letters a-z and `?`; glyph units greedy (`cth ckh cph cfh`, then `ch sh`, then one each). Last line holds `<$>`. Gap line holds `<->` or `<~>`. Full line = paragraph line, not last, no gap. Decision set: `$L=B`, `$I=S`, at least 6 full lines. Other set: every other page with at least 10 paragraph lines and at least 6 full lines. The IT2a text holds no braces or apostrophes, so the loader-era question (letters inside `{...}` deleted before T796 kept them) does not arise; one IT2a loader. ZL3b (exploratory): `[a:b]` takes `a`, braces dropped, `,` splits words.

## Statistic, null, control

D = per page mean of last 3 full lines minus mean of the other full lines, equal page weights. Null: 10,000 within-page shuffles (`random.Random(1630)`, `random.shuffle` per page in page order); p_hi = (1 + #{D_null >= D_obs - 1e-9})/10001. Exact null mean is 0 and exact null variance per page is n^2 s^2 / (3 (n-3)(n-1)) with s^2 the population variance of the page's line values; reported as a check on the logged null sd. Control: 20 draws, each permutes full-line order per page (`random.Random("t1630-order-d")`), unplanted = permuted, planted = +max(1, round(0.08 g)) glyphs on the last 3 full lines by repeating a random glyph inside a random word (`random.Random("t1630-plant-d")`), each copy tested against 10,000 shuffles (`random.Random(1630 + 1000*(d+1))`). Gates: planted p < .01 in at least 18 of 20, unplanted at most 1 of 20.

## Tolerances (fixed now)

| kind | rule |
| --- | --- |
| counts (pages, lines, pages with D < 0), D, glyph-unit and word means, exact null sd | equal to the last printed digit of the target |
| draw-based p (target 10,000 shuffles, own 10,000) | abs diff <= 4 sqrt(SE_t^2 + SE_o^2) + half the last printed digit, SE = sqrt(p(1-p)/10000) |
| p at 0, 1 or the floor 1/10001 in either run | SE from pooled pbar = (h_t + h_o + 1)/(n_t + n_o + 2), SE = sqrt(pbar(1-pbar)/n) per run, same 4 SE + half digit rule |
| control counts (k of 20 draws, one p per draw) | proportions k/20; same rule with n = 20 and the pooled SE when k is 0 or 20; the gate outcome (>= 18, <= 1) must also hold in my run |
| hash order | none expected; run with PYTHONHASHSEED 0 to 4 and compare bytes |

The draw counts are the ones in the T1630 plan (10,000 shuffles, 20 control draws). T1630's code is not supplied; if it turns up afterward, the counts are re-judged and the change is noted.

## Deciding rows

IT2a recipe set: eligible pages (23); full lines (794); D last 3 glyphs (-3.7175); p_hi last 3 (1.0000); pages with D < 0 (19 of 23); first 3 minus rest (+2.35) and its p_hi (.0001); control planted count (20 of 20) and unplanted count (0 of 20) with both gates; the call (refuted: D <= 0). Everything else is reported and judged but is not deciding: last 3 glyph units (-2.75), last 3 words (-0.42), first 3 words (+0.34, p_hi .013), null sd (0.54 glyphs, 0.15 words), IT2a other-pages row, ZL3b rows (exploratory), CREMMA calibration (exploratory; run only if the data can be fetched), post-verdict profile (exploratory; its bins are not defined well enough to rebuild).

## Order

1. count: eligible, line values, scores, exact null. 2. control. 3. blind.csv (each deciding number, mine, tolerance, pass or fail). 4. Only then look for and read any t1630 script. 5. checks.csv, README.md, two byte-identical runs, hash seeds 0 to 4.

Python standard library only, one process under `nice -n 10`.
