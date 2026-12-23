# T1598: do tied ranks cross a logged rho bar?

## Verdict: undecided

No deciding row crosses its bar under average ranks. F062, F185 and F566 reproduce and keep their calls.

The verdict is undecided only because of `t487_sweep.py` (F559). Two of its 35 drift rhos miss the reproduction
tolerance fixed in `plan.md`, by at most .00014. The plan says a script that does not reproduce is not judged.

| Finding | Reproduces with position ranks | Deciding rows | Crossing | Judged |
|---|---|---:|---:|---|
| F062 | yes, under the brace-deleting loader | 2 | 0 | yes |
| F185 | yes | 3 | 0 | yes |
| F559 | no, 2 of 35 rhos | 2 | 0 | no |
| F566 | yes, `t498.json` byte for byte | 15 | 0 | yes |

## Main values

Drift rho is between page word differences and page distance. F062's rho is between glyph pair preferences.

| Finding | Quantity | Logged | Position ranks | Average ranks | Bar | Call, logged and average |
|---|---|---:|---:|---:|---|---|
| F062 | Voynich A rho | +.46 | +.459 | +.471 | .2 above each language | holds, holds |
| F062 | Voynich B rho | +.62 | +.622 | +.624 | .2 above each language | holds, holds |
| F062 | largest language rho | +.09 | +.089 | +.094 | | |
| F185 | herbal A rho; p | +.198; .005 | +.198; .005 | +.190; .005 | rho > .1, p < .01 | drift, drift |
| F185 | Latin rho; p | +.278; .005 | +.278; .005 | +.276; .005 | rho > .1, p < .01 | drift, drift |
| F185 | Naibbe rho; p | +.006; .413 | +.006; .413 | +.005; .413 | p >= .05 | no drift, no drift |
| F559 | control 4 | fail | fail | fail | r = 1 above r = 0, p < .01 | fail, fail |
| F559 | most seeds matching at any r >= .05 | 2 of 5 | 2 of 5 | 2 of 5 | < 3 | none, none |
| F566 | grid r = .1, A median rho | +.126 | +.126 | +.126 | | |
| F566 | held-out B seeds matching | 3 of 5 | 3 of 5 | 3 of 5 | >= 3 | holds, holds |
| F566 | verdict | undecided | undecided | undecided | | |

Calls are the same under every hash seed run. All rows are in `rows.csv`, the 22 deciding rows in `calls.csv`.

## The two cells that miss

| Cell | Logged | Seeds 0 to 4 | Seeds 0 to 59 |
|---|---:|---|---|
| r = .05, seed 456 | .05063 | .05031 to .05050 | .05011 to .05070 |
| r = .2, seed 456 | .07557 | .07513 to .07545 | .07509 to .07594 |

The logged run fixed no hash seed. `t156_161.js` sums over a set, so near-equal page distances swap position
ranks, as F559's caveat says. Each of the 60 seeds gave its own value, so five seeds understate the range.

The 60-seed run was made after seeing the miss and is outside the plan. Both logged values lie inside its range,
though no seed gave either one exactly. If that range is accepted, F559 reproduces, none of its rows crosses, and
T1598 reads supported. That is a change to the tolerance after the fact, so it is not applied here.

## What moves without crossing

These are not calls, but a reader of the findings' numbers would see them.

| Finding | Number | Position ranks | Average ranks |
|---|---|---|---|
| F062 | range of the 5 languages | -.18 to +.09 | -.06 to +.09 |
| F062 | Timm rho | +.12 | +.16 |
| F566 | r at which the progressive control passes | .1, .2, .4 | .1, .2, .4, .7, 1.0 |
| F566 | progressive control median rho at r = .2 | +.318 | +.450 |
| F566 | grid r = .2, A median rho | +.281 | +.325 |
| F566 | grid r = 1.0, A median rho | +.143 | +.280 |

The larger sheet-mutation shares move most. F566's `controls` field, "rho > .15 at r .1-.4", holds only with
position ranks. With average ranks it is r .1 to 1.0.

F062 was also reproduced under the committed loader, which keeps brace letters: 72 cells per section against the
logged 73, A +.453 and B +.616 with position ranks, +.465 and +.620 with average ranks. The call holds. The branch
`runs/i1187-t1584`, not merged into main, had already rerun F062 this way with the same call.

## Text slips

None found. F185's caveat already states the average-rank value.

## Unstated steps

| Step | Convention used |
|---|---|
| Average rank | mean of the tied values' 0-based positions, so the mean rank is unchanged |
| Swap point | `t063_two_processes.rank` and `t177_183.ranks`, the names the callers look up |
| `t177_183.py` | only `t183(repo)` run; its other functions use no rank |
| Loader | brace letters deleted for F062, kept for the other three, as each was logged |
| Hash seeds | 0 to 4; 0 only for `t498_sheet_mutate.py`, which asserts it |
| F559 control 4 | read from the sweep's r = 0 and r = 1 rows; `t487_sheet_revision.py` not run |
| F566 call | the verdict, controls 1 to 4, and each bar its sentence states |

## Departures from the plan

- `plan.md` says to reproduce before reading any average-rank value. Both rank versions ran in one batch and one
  script checked them together. No tolerance or deciding row was changed afterward.
- F559's average-rank values were therefore computed. `rows.csv` marks them `judged = no`.

## Scope

- `census.csv` covers the 28 listed scripts. `scan.py` is a cipher key search; it has no rank correlation and was
  not run.
- `scorecard.py` imports `drift` from `t177_183.py`. A text search finds 45 unlisted scripts that import from
  one of the two, so any drift they compute uses position ranks. They were not checked or rerun.

## Commands

Data: `~/Source/voynich-research` (816e49d) and `~/Source/voynich-log/dl`. Python 3.14, standard library,
`nice -n 10`, one command at a time.

| Command | Exit |
|---|---:|
| `python3.14 -P -s -B scripts/t1598_run.py check` | 0 |
| `scripts/t1598_all.sh <scratch> 1` (42 runs, `exit.tsv`) | 0 |
| `scripts/t1598_all.sh <scratch> 2` | 0 |
| `scripts/t1598_compare.sh <scratch>` (108 files, 0 differ) | 0 |
| `python3.14 -B -s scripts/t1598_rows.py` (twice, same bytes) | 0 |
| `scripts/t1598_cells.sh` (after the miss, `cells.tsv`) | 0 |

`<scratch>` is any new directory. The runs take under four minutes per pass.
