# T1276: recount of T806

**Supported.** All 26 deciding values match under T806's conventions. One reported gate count falls
outside its tolerance, from noise in how the plant weight is tuned.

| Deciding value | ZL, T806 | ZL, recount | IT2a, T806 | IT2a, recount |
|---|---:|---:|---:|---:|
| B pairs one apart | 12,815 | 12,815 | 12,540 | 12,540 |
| B E1 | +.095 | +.095 | +.096 | +.096 |
| B E2 | +.009 | +.009 | +.008 | +.009 |
| B E2 p | .18 | .17 | .19 | .19 |
| B D | +.097 | +.097 | +.093 | +.093 |
| B L p | .85 | .86 | .13 | .15 |
| A pairs one apart | 4,261 | 4,261 | 3,997 | 3,997 |
| A D | +.066 | +.066 | +.075 | +.075 |
| placebo D p | .52 | .52 | .55 | .55 |

The p values of E1 and D, and the placebo's E1 p, also match. Every row is in `checks.csv`.

## Independence

`plan.md` was pushed first (2a270ab7). The first-pass counts, `first/score.json`, were pushed next
(943b4688). Only then did I read `scripts/t806_*`, T806's JSON outputs and issue #409. No T806 log
was opened. The session had no memory of T806's code.

## What the first pass got wrong

Pair counts one apart were exact from the start. 13 of the 26 deciding values failed, nearly all from
one step: T806 also splits the exchange cells by whether the line opens a paragraph. The filed rule
in #409 says so; `plan.md` and the README of T806 do not repeat it.

## Unstated steps

Each effect is that convention alone against the first pass. Full figures are in `unstated.csv`.

| Step, as T806 does it | Effect |
|---|---|
| Cells: page, first glyph, paragraph-first line | B D .100 to .096 (ZL), .097 to .093 (IT2a). E1 and E2 fall by .005 to .021 |
| Pairs never straddle a gap | Fewer pairs three apart only. A IT2a D .085 to .086 |
| V from the observed arrangement, also dividing every draw | E1, E2, D unmoved. L and L p move: B IT2a L p .032 to .103 |
| Position means pool one language | None, same as the first pass |
| Gate: shared null, weight tuning, matching and split plants | Gate only, not deciding |

## Read the claim with these

These come from the first-pass conventions, so they do not change the verdict.

- The tie between touching words holds either way: D +.100 and +.097, p .001.
- "Words two or three apart barely correlate" leans on the paragraph-first cells. Without them B E2
  is +.017 (p .035) in ZL and +.014 (p .06) in IT2a.
- L's null mean is near 1, so L is sensitive to how V is taken. In IT2a, L p is .03 in the first pass
  and .15 under T806's conventions. ZL stays high (.43 and .86), so "long pairs not found" holds:
  the rule needs both files.

## The one failing row

| Gate, ZL, match .035, D calls in 200 | Calls | Mean E1 | Weight |
|---|---:|---:|---:|
| T806 | 183 | .034 | .152 |
| recount, own tuned weight | 193 | .037 | .166 |
| recount, at T806's weight | 180 | .033 | .152 |

The tolerance in `plan.md` (8.3 calls) covers noise over runs but not over the 40-plant tuning.
Ten pilot seeds give weights from .140 to .166 (`diag.json`). The arm clears its bar of 160 either
way (`results/t806/README.md:24`). All other gate counts match, and every arm is within its bar.

## Text slips in T806

- `results/t806/plan.md:16` says positions are pooled "over the file". The code pools the pages of
  one language (`scripts/t806_tie.py:96`).
- `results/t806/t806.svg:5`, from `scripts/t806_graph.py:21`, says words are exchanged "within page
  and first glyph". The cells are also split by paragraph-first line (`scripts/t806_tie.py:80`).

## Not checked, and departures

- F901's "rerun here: score identical" was not rerun; T806's script needs numpy.
- The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini with `python3.14`.
- Gate arms for shortening and split words use 199 draws a run, against T806's 999.

## Commands

`D=~/Source/voynich-log/dl/ivtff`, `O=results/t1276`, each as
`nice -n 10 python3.14 -I -B`.

| Command | Exit |
|---|---:|
| `scripts/t1276_recount.py $D $O/first` (at 943b4688) | 0 |
| `scripts/t1276_recount.py $D $O score` | 0 |
| `scripts/t1276_recount.py $D $O gate` | 0 |
| `scripts/t1276_diag.py $D $O` | 0 |
| `scripts/t1276_check.py $O` | 0 |

All but the first ran a second time into a scratch folder. `cmp` found `score.json`, `steps.json`,
`gate.json`, `diag.json`, `checks.csv` and `unstated.csv` identical (exit 0). The `first` entry of
`steps.json` repeats the first pass's counts, values and p values.
