# T1490: does an independent recount reproduce T304's parallel-reading test?

**Verdict: supported.** Every deciding value reproduces. The controls pass as printed, and the call follows: Voynich A+B near minus far is +0.0034 (-0.0077 to +0.0127), the interval includes 0, so T304's call "not supported" stands and F306's reading (no sign of parallel reading) holds under this recount.

0 failing checks of 40 (`checks.csv`). The reproduction needed several steps that neither T304's report nor its task row states (table below). Without them the recount does not reproduce. That is a plan defect, not a failing check.

## What was tested

Whether T304's values follow from its stated rule, recomputed by a runner who did not write it. The scribe-process question: whether a copyist's eye moved down the source page in step with his own pen, so that words copied from the page written beside it sit at the same relative height. Prediction: near minus far < 0.

## How it was run

1. `plan.md` written before any count (tolerances, deciding rows, own conventions).
2. First pass from the plan's own conventions (`scripts/t1490_recount.py`, standard library only), frozen in `first_pass/` with hashes before the reviewed code was opened. It did not reproduce: 48 sheets, but 16,603 matched tokens against 6,049 and near .3258.
3. Then read `t304_parallel.py`, `t130_133.zl_lines`, `t282_sheets.load`, `anomaly_map.headers`, `t796_rerun.py` (for the logged-era loader). Taken from them: the unstated steps below. Nothing was imported or run from them.
4. Recount under those conventions (`scripts/t1490_checks.py`), 20 bootstrap seeds for the endpoint spread, one-step-at-a-time flips, stand-in controls.

I also read the T286 and T287 reports to see whether they define the scribe. They name S79's `fabriquer2` and `REGLAGES.json` settings but not the generator, so the FILLER and PLANTED rows are taken as printed. No scribe was rebuilt.

Loader: T304 logged its values (2026-12-19) under the reader that keeps letters inside `{...}`. That is the current loader, and it reproduces. The logged-era discarding loader (T796) does not (6,093 tokens, far .3234, +.0035). So the judging loader is the committed one and no second set of values is needed.

## Results (A+B, A, B)

| Row | Value | Target | Own (seed 11, same stream) | Tolerance | Result |
|---|---|---:|---:|---|---|
| A+B | sheets | 48 | 48 | exact | pass |
| A+B | matched tokens | 6,049 | 6,049 | exact | pass |
| A+B | near mean | .3269 | .326919 | last digit | pass |
| A+B | far mean | .3235 | .323548 | last digit | pass |
| A+B | near minus far | +.0034 | +.003370 | last digit | pass |
| A+B | CI low | -.0077 | -.007698 | .0024 | pass |
| A+B | CI high | +.0127 | +.012696 | .0014 | pass |
| A | sheets / tokens | 28 / 1,146 | 28 / 1,146 | exact | pass |
| A | near / far / diff | .3173 / .3159 / +.0013 | .317253 / .315937 / +.001316 | last digit | pass |
| A | CI | -.0109 to +.0123 | -.010879 to +.012262 | .0027 / .0015 (exploratory) | pass |
| B | sheets / tokens | 20 / 4,903 | 20 / 4,903 | exact | pass |
| B | near / far / diff | .3292 / .3251 / +.0040 | .329178 / .325146 / +.004032 | last digit | pass |
| B | CI | -.0084 to +.0151 | -.008425 to +.015104 | .0021 / .0017 (exploratory) | pass |
| Call | A+B CI vs 0 | not supported | not supported (includes 0 in 20 of 20 seeds) | rule | pass |

Deciding rows: A+B, A and B sheets, tokens, near, far, difference; A+B CI ends; control gates; the call. Exploratory: A and B CI ends, stand-in controls, flips.

Tolerance for a CI end: 4 * sqrt(SE_t^2 + SE_own^2) + 0.00005. SE_own is the SD of the endpoint over 20 own seeds (A+B: low .00041, high .00025; A .00047, .00026; B .00036, .00030). SE_t = SE_own * sqrt(2000/2000), since the target code runs 2,000 draws (`REPS`, `t304_parallel.py:12`).

Seed 11 with the reviewed unit order gives the printed ends to the last digit. That is the same draw stream, so it shows the data and units are the same. The independent-seed means (A+B -0.0070 to +0.0131) are inside the tolerance too.

The task row's rounded values (+.003, -.008 to +.013, A +.001, B +.004) match as well.

## Controls

| Control | Printed | Check | Result |
|---|---|---|---|
| FILLER | +.0010 (-.0078 to +.0088), near .3227, far .3217 | printed near minus far matches the printed diff within rounding; CI includes 0 with margin 31 SE of an endpoint | pass, as printed |
| PLANTED | -.1128 (-.1193 to -.1060), near .1966, far .3093 | printed diff within rounding (-.1127); upper end below 0 by 522 SE | pass, as printed |

The gate uses one bootstrap seed. The margins are far beyond 4 SE, so it is not decided by one draw. Endpoint SE here is estimated as 0.0598 times the bootstrap SD from the printed interval width, because the scribe data is not rebuilt.

Exploratory stand-in controls on the real Voynich pages, with my own construction (not the T287 scribe):

| Stand-in | Near minus far (CI) | Gate |
|---|---|---|
| heights shuffled within each page | +.0043 (-.0048 to +.0106) | includes 0 |
| each token matched on the previous sheet page pulled to the match height, noise sd 0.1 | -.0662 (-.0808 to -.0553) | below 0 |

So the statistic as rebuilt does detect an in-step copy of this size on these pages, and does not invent one.

## Unstated-steps table

Each row flips one step from the reviewed code's convention to my first-pass convention (A+B, seed 11). "Needed" means a deciding value then misses its target.

| Step | Reviewed convention (location) | My first-pass convention | A+B effect of flipping alone | Needed |
|---|---|---|---|---|
| Page identity | folio number plus r or v, so f85r1, f85r2 and f86v3..6 join one page (`t282_sheets.py:18,23-24`, `t304_parallel.py:99`) | each sub-page its own page | tokens 6,609, near .3288, diff +.0050 | yes |
| Direction of a near pair | tokens of the earlier page (file order) matched in the later one only (`t304_parallel.py:111-112`) | both directions | tokens 12,287, diff +.0041 | yes |
| Far pages | 3,000 pairs per language, sampled with seed 17 from pairs a<b in other quires (`t304_parallel.py:12,114`) | all far pairs | far .3229, diff +.0040 | yes |
| Paragraph first line | `<%>` in the line or marker `@` (`t130_133.py:18`) | marker `@` or `*` | tokens 7,595, diff +.0068 | yes |
| Top 30 ties | `Counter.most_common`, first seen wins (`t304_parallel.py:102`) | ties by spelling | tokens 6,022, near .3279, diff +.0037 | yes |
| Word filter | whole word must be a-z (`t130_133.py:20`) | any word without `?` | near .3268, diff +.0033 | yes (last digit) |
| Lines counted for height | only lines with at least one such word (`t130_133.py:21`) | all paragraph lines | same as the row above | yes (last digit) |
| `<~>` | tag removed, words not split (`t130_133.py:19`) | word break | tokens 6,052 | yes (3 tokens) |
| `<->` | word break (`t130_133.py:17`) | word break | none | no |
| `[a:b]` | first reading kept (`t130_133.py:17`) | first reading | none | no |
| Commas | word break (`t130_133.py:19`) | word break | none | no |
| `{...}` | letters kept (current loader); logged-era loader deleted them | both run | deleted: tokens 6,093, far .3234, diff +.0035 | yes: the kept-letters loader reproduces |
| Apostrophes, `@NNN;`, `?` | word dropped by the a-z filter | kept, except `?` | see word filter | covered above |
| Glyph units (cth, ckh, cph, cfh, ch, sh) | words are glyph tuples; equality is the same as string equality for a-z words | strings | none | no |
| Sheet | quire `$Q` plus bifolio `$B`, leaf `$F` in abcdefuvwxyz (`t304_parallel.py:107`) | `$Q`, `$B` | none | no |
| Unit pooling | A and B near units and far pairs joined for A+B; tokens pooled | same | n/a | n/a |
| Relative height | (line index + .5) / lines on the page (`t304_parallel.py:61`) | same | n/a | n/a |
| CI seed | `random.Random(11)`, 2,000 resamples, near then far each draw (`t304_parallel.py:74-79`) | seed 1490 | ends -0.0069 / +0.0129 (inside tolerance) | no |
| ZL drawing gaps `<->`, fRos | not relevant to paragraph text of A and B | | | no |
| Scribe generator and unit sizes | S79 text, 4-page blocks, far pairs at least 20 pages apart, 3,000 far pairs, seeds 21-23 (`t304_parallel.py:12,84-91`) | not rebuilt | | controls taken as printed |

Eight of the steps are needed to reproduce and none appears in the T304 report or task row. A reader who follows only the stated rule gets 16,603 tokens (first pass, `first_pass/`). A report-level fix: add the page-merge rule, the one-way pair direction, the far-pair cap and seed, the first-line rule, and the CI seed.

Far mean as a draw-based value: across 30 other far-sample seeds the A+B far mean is .3238 (SD .00025) and the difference +.0032 (SD .00025) (`far_sample_spread.txt`). The printed far .3235 matches at the code's own seed 17 and sits within 1.2 SD of that spread. Sampling each language to 3,000 pairs weights A's far pairs less than all-pairs would, so the all-pairs far mean (.3229) differs by design, not by noise.

## Reproducibility

`scripts/t1490_checks.py` output (`summary.txt`, `checks.csv`) is byte-identical across two runs and PYTHONHASHSEED 0 to 4. The code sorts all sets and dicts. The reviewed code ran on Python 3.10 and this recount on 3.13. `random.choices` and `random.sample` gave the same streams.

## Files

- `plan.md`, `checks.csv`, `summary.txt`, `far_sample_spread.txt`
- `first_pass/` (frozen first-pass counts, `SHA256SUMS`), `second_pass/` (first runs under the reviewed conventions)
- `scripts/t1490_recount.py`, `scripts/t1490_checks.py`, `scripts/t1490_farse.py`

## Open leads

- The T286 and T287 reports do not define the scribe generator, so the FILLER and PLANTED rows cannot be recounted from them. A recount of those rows would have to read the S79 code.
- F306 says writing order within a sheet is unknown. The near pairs here are one-way in file order, so they mix consecutive and non-consecutive pages, as the planted control does. My in-step stand-in plants against the previous page only, which gives a smaller effect (-.066) than the T304 PLANTED row (-.113).
