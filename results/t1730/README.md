# T1730: does an independent recount reproduce T1716's glyph-pair twins leaning together?

**Verdict: supported.** Every deciding value of T1716 reproduces from its stated rule, with a loader
and null rebuilt without reading any `t1716`, `t1712` or `t1663` script. The three gates pass, and the
call (p < .01, supported) follows. Issue #1336. Method and tolerances: [plan.md](plan.md), written before
any count. Each row, my value and the tolerance: [blind.csv](blind.csv). No decoding.

`blind_IT2a_saved.csv` holds the IT2a rows as saved before any reviewed script was read. The GC2a and
size rows in `blind.csv` were added after the loader was read (see unstated steps).

## Deciding values (IT2a)

| Value | Target | Mine | Tolerance | Result |
|---|---|---|---|---|
| Mid-line twin tokens, of them in two pairs | 9,642, 4,450 | 9,642, 4,450 | exact | pass |
| T1663 cells, pages (V ≥ 2) | 311, 148 | 311, 148 | exact | pass |
| T1663 cells ch/sh, o/qo, t/k | 132, 89, 90 | 132, 89, 90 | exact | pass |
| T1663 mean z² (section and hand held: cells, mean) | 3.544 (233, 2.85) | 3.544 (233, 2.85) | exact | pass |
| Twin pairs; ch/sh, o/qo, t/k; A, B | 1,413; 200, 711, 502; 13, 1,400 | same | exact | pass |
| Mean product | .413 | .413 (.41327) | exact | pass |
| ch/sh, o/qo, t/k | .470, .564, .176 | .470, .564, .176 | exact | pass |
| p of the mean product | .0001 (0 of 10,000) | .0001 (0 of 10,000) | pooled SE, ± .0004 | pass |
| Null q99, null max | .109, .216 | .109, .183 | ± .0086, ± .065 | pass |
| Within section and hand: null mean, p | .191, .0001 | .1905 (exact), .0001 | ± .0019 | pass |
| Calibration, forecast, control | 0/20, 1000/1000, 20/20 | 0/20, 1000/1000, 20/20 | pooled SE | pass, outcomes equal |
| GC2a: lines, mid-line tokens (T1607) | 3,840, 27,284 | 3,840, 27,284 | exact | pass |
| GC2a: twin pairs, mean product | 1,618, .411 | 1,618, .411 (.41054) | exact | pass |
| GC2a: p, null q99 | .0001, .099 | .0001, .099 | as above | pass |
| GC2a: gates | 0/20, 1000/1000, 20/20 | 0/20, 1000/1000, 20/20 | pooled SE | pass |

`blind.csv` has 60 rows, 38 deciding, and none fails.

## Not deciding

| Value | Target | Mine |
|---|---|---|
| Currier A, B mean product (IT2a) | .743, .410 | .743, .410 |
| p ch/sh, o/qo, t/k | .0009, .0001, .0022 | .0009, .0001, .0019 |
| Within section and hand p, ch/sh, o/qo, t/k | .0063, .0002, .0018 | .0053, .0001, .0008 |
| Size: independent copies p < .01, p ≤ .05 | 7, 49 of 1,000 | 11, 57 of 1,000 (1,000 draws each) |
| Size: largest mean product | .148 | .149 |
| GC2a ch/sh, o/qo, t/k, A, B | .517, .540, .150, .182, .413 | same |
| GC2a null max | .185 | .158 |

Both size counts sit within the pooled tolerance of T1716's (7 vs 11, 49 vs 57), though mine are higher.
The null max (.183 vs .216, GC2a .158 vs .185) is lower in both files. The gap is about 1.7 SE of a
maximum of 10,000 draws, so it is within the rule, but it runs the same way twice.

## Unstated steps

All were settled by the reviewed code's convention. Each was first tried against a number the reports
state, except where marked.

| Step | Convention taken | Settled by |
|---|---|---|
| Twin lists | GC2a lists of `results/t1607/pairs.json`, both files; not rebuilt from T1607's rule | T1663 plan; counts 19, 23, 25 and A/B token counts of `pairs.md`, which match exactly |
| Drawing gap `<->`, `<~>` | word break | 9,642 and 4,450 tokens; removing it gives 9,340 and 4,330 |
| Drop words, then count the line | lines of 4 or more words after dropping `?`, `!` words | not told apart by any stated number (3,833 vs 3,836 IT2a lines); the loader code drops first |
| Loci | locator `@` or `+`, type starting `P` | 9,642 tokens |
| Commas (GC2a only) | word break | 3,840 lines, 27,284 tokens; `.` alone gives 3,822 and 25,664. IT2a has no commas. |
| `[a:b]`, `{..}`, `@nnn;`, apostrophes (GC2a only) | first reading, contents kept, one unit, deleted | read from the loader after IT2a was saved; confirmed by 3,840, 27,284 and the 67 twin counts |
| GC2a to EVA | `results/t442/t442b_tables.json`, unit by unit, unknown unit gives `?` and drops the word | 3,840, 27,284, 1,618 pairs |
| Native `!` | word dropped, though the table maps `!` to `sh` | 27,284 |
| Null permutation | each twin's values sampled for its product cells from all its cells in the language | same distribution as a full shuffle; the target shuffles whole blocks, 10,000 times |
| Quantile | 9,900th smallest of 10,000 | |
| Forecast draws | the target reuses its 10,000 permutations for every copy; mine used 1,000 per copy | cost; the lowest copy (.382) sits above any null max seen (.258), so 10,000 draws would not change the count |

The plan leaves the comma, brace, bracket and EVA-rendering steps to the loader, and the IT2a counts
cannot decide them. GC2a needed them. That is a plan gap, not a failed check. The T1716 plan also omits
`t1600.py`, `t442_ivtff.py`, `t442_load.py` and `t442b_tables.json` from its inputs.

The committed loader reproduces every logged value, so no earlier reading (such as one that deleted
brace letters) is needed. IT2a has no braces.

## Commands

Python 3.13, standard library, `nice -n 10`, 4 worker processes. `DL` is the data folder.

| Command | Exit |
|---|---|
| `python3 -B scripts/t1730.py cells IT2a DL results/t1730` | 0 |
| `python3 -B scripts/t1730.py loadercheck IT2a DL results/t1730` | 0 |
| `python3 -B scripts/t1730.py calibration IT2a DL results/t1730` | 0 |
| `python3 -B scripts/t1730.py forecast IT2a DL results/t1730` | 0 |
| `python3 -B scripts/t1730.py control IT2a DL results/t1730` | 0 |
| `python3 -B scripts/t1730.py score IT2a DL results/t1730` | 0 |
| `python3 -B scripts/t1730.py size IT2a DL results/t1730` | 0 |
| the same six, with `cells`, `loadercheck`, `calibration`, `forecast`, `control`, `score`, for GC2a | 0 |
| `python3 scripts/t1730_blind.py results/t1730` | 0 |
| `bash scripts/t1730_repeat.sh DL <scratch>` | 0 |

The repeat made `cells` and `loadercheck` of both files again under `PYTHONHASHSEED` 0 to 4, and the
calibration, control and score of both files and the IT2a forecast again under seeds 1 and 2. All 22
comparisons are byte-identical (`repeat.log`). Draws use `random.Random` seeds of mine (1730x), so they
match the target in distribution, not by value, and the seed does not change any output.

## Limits

* The twin lists are taken as given. Whether T1607's rule produces them was not checked.
* The calibration and control gates use 20 copies, so their tolerance admits 0 to 4 of 20. The forecast
  and the size test carry the real power and size information.
* This recount shows the numbers follow from the rule. It does not test T1716's own limits: the null
  breaks page pairing only, and section, hand, subject or copying of nearby forms can all align twins.

## Files

`plan.md`, `blind.csv`, `blind_IT2a_saved.csv`, `cells_*.json`, `loadercheck_*.json`,
`calibration_*.json`, `forecast_*.json`, `control_*.json`, `score_*.json`, `size_IT2a.json`,
`size_IT2a.log`, `repeat.log`. Scripts: `scripts/t1730.py`, `t1730_lib.py`, `t1730_blind.py`,
`t1730_repeat.sh`.
