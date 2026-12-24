# T1718: independent recount of T1712 (shared stroke lean of run-length twins)

Issue #1323. Recount of T1712 (#1317), judged on `IT2a`. `GC2a` is exploratory.

## Verdict: supported

Every deciding row matches (0 of 25 deciding rows fail; `checks.csv`, 50 rows in all). The three
`IT2a` gates pass in the order set in `plan.md`, and the call follows: mean product 1.0423 over 574
twin pairs, p = .0001 (0 of 10,000 permutations at or above it). `GC2a` agrees (.9324 over 686,
p = .0001, gates 0 of 20, 1,000 of 1,000, 20 of 20).

## Deciding rows (`IT2a`)

| Row | T1712 | Mine | Rule | Result |
|---|---|---|---|---|
| Lines / mid-line tokens | 3,833 / 25,726 | 3,833 / 25,726 | exact | match |
| Listed words with a different mid-line count | 0 | 0 of 24 | exact | match |
| Twins e / i | 12 / 8 | 12 / 8 | exact | match |
| Cells with V >= 1 | 323 | 323 | exact | match |
| Products (e / i) | 574 (440 / 134) | 574 (440 / 134) | exact | match |
| Units (e / i), pages | 71 (40 / 31), 48 | 71 (40 / 31), 48 | exact | match |
| Mean product | 1.042 | 1.04232 | 3 decimals | match |
| e / i mean product | .533 / 2.714 | .53326 / 2.71388 | 3 decimals | match |
| Currier A / B mean, units | -.015 (2) / 1.050 (69) | -.01491 (2) / 1.04974 (69) | 3 decimals | match |
| Null mean | -.003 | -.00544 | tol .0055 | match |
| Null q99 | .222 | .2194 | tol .0265 | match |
| Null largest | .394 | .3637 | tol .2514 | match |
| p of the mean product | .0001 (0 of 10,000) | .0001 (0 of 10,000) | pooled-p rule | match |
| Calibration, p < .01 | 0 of 20 | 0 of 20 | bar <= 1 | match |
| Forecast, p < .01 | 1,000 of 1,000 | 1,000 of 1,000 | bar >= 970 | match |
| Control, p < .01 | 20 of 20 | 20 of 20 | bar >= 18 | match |
| Call | supported | supported | p < .01 | match |

Not deciding, also match: `e`/`i` Currier B means (.538 / 2.714), mean over page and class (1.126
`IT2a`, 1.318 `GC2a`), all `GC2a` rows. The size arm (1,000 independent-lean copies): 12 below .01
(target 7) and 59 at or below .05 (target 47), inside the share tolerances (.0183, .0407). Median
-.0060, largest .2647 (target -.003, .232).

The null largest is loose (tolerance .25) because a maximum of 10,000 draws is noisy; my `IT2a` null
largest is .364 against .394, and my `GC2a` is .426 against .368.

## Positive control

Reported before the manuscript was scored (commit 0c7d8a3d, then the score in 3b721c4f). `IT2a`
control 20 of 20, copy statistic min .429, median .715. Forecast copy statistic min .328, median
.677. Calibration copy statistics ran from -.099 to .133 (median -.035).

## Unstated steps

The reports leave these open. "Reviewed code" is what I read after the counts were saved.

| Step | Taken | Source | Effect when toggled |
|---|---|---|---|
| Locus lines | `P` type, locator `@` or `+` | T1677 loader of mine, read from reviewed `t1600.load` earlier | not toggled |
| Dropped words | `?` or `!` in a word drops it; apostrophes removed | same | not toggled |
| Place of a dropped word | tokens counted after dropped words leave (`place=kept`) | fitted: the in-place reading gives 579 products on `IT2a`, 679 on `GC2a`, not 574 / 686 | see below |
| Braces `{..}` | brace characters removed, contents kept | reviewed `t442_ivtff` reads the same | deleting the letters changes no count and no score on either file |
| Lines | 4 or more kept words | same | not toggled |
| `[a:b]` and gaps | first reading; `<->`, `<~>` are gaps | same | not toggled |
| `GC2a` | EVA from `t442b_tables.json["GC"]` | the task's own input | not toggled |
| Twins | `t1639_pairs.md`, drop `aiiin`/`aiin`, longer form is A | T1679 plan | exact counts match |
| Fifth of the line | `5 i // (n - 1)`, i from 0 | T1679 report | counts match |
| Null blocks | permute z within twin and Currier language, sorted order, `Random(1712)` | T1712 report | reviewed `t1712.Null` does the same |
| Plant | rejection redeal, common odds scale; gauss(0,.6) per page, class, twin; coin +-.6 per page, class | T1696 report | reviewed `t1696.planted` does the same |
| Seeds for plants | mine (17121 to 17124); the target's draw order is not stated | none | gates are bars, so seeds do not decide |

In-place reading (`place=inplace`): `IT2a` 579 products, 71 units, mean 1.0335; `GC2a` 679 products,
76 units, mean .9444. Neither reproduces the published counts, so the judged setting is
`place=kept`. Under it the committed loader (`t1600.load` with `keep_places=False`) and mine agree.
No fitted step moves a deciding row: the brace toggle changes nothing, and the one toggle that does
change counts is rejected by the published counts.

## How independent

I read `results/t1712`, `t1696`, `t1679` README.md and plan.md, `t1639_pairs.md`, the task rows and
the T442b table before any count. The loader and the conditional-draw idea are my own earlier code
from T1677 (`scripts/t1677_recount.py`); writing that I had read `t1663.py`, `t1600.py`,
`t442_ivtff.py` and `t442_load.py`. The printed target values were known, so the count rows are not
blind. I opened `t1712.py`, `t1696.py`, `t1663.py` and `t1600.py` only after the counts, gates and
score were committed, to fill the table above. No other runner's notes on T1712 were opened.

## Reproducibility

| Check | Result |
|---|---|
| Full run, `PYTHONHASHSEED=0` (committed files) vs full rerun at `PYTHONHASHSEED=4` | cells, calibration, forecast, control, score, size: `cmp` identical (`IT2a` and `GC2a`; size `IT2a` only) |
| Seeds 1, 2, 3, cells and score phases | `cmp` identical to the committed files |

Python 3.10.0 without `-I` or `-E`. Every order in the script is sorted, so the hash seed has no
effect.

## Commands (all exit 0)

```
python3 -B -s scripts/t1718_recount.py cells DL results/t1718          # ~1 s
python3 -B -s scripts/t1718_recount.py gate calibration|forecast|control DL results/t1718   # ~46 s, ~15 min for both
python3 -B -s scripts/t1718_recount.py score DL results/t1718          # ~14 s
python3 -B -s scripts/t1718_recount.py size DL results/t1718           # ~10 min, IT2a
python3 -B -s scripts/t1718_compare.py results/t1718                   # 50 rows; 0 fail; 0 deciding fail; supported
```

`DL` is the T1679 data folder. Exit codes of the rerun and toggle runs are in `rerun_log.txt`.

## Files

`plan.md` (commit 7dec6e2c, before any count), `cells_*.json`, `calibration_*.json`,
`forecast_*.json`, `control_*.json`, `score_*.json`, `size_IT2a.json`, `checks.csv`, `rerun_log.txt`.
