# T1755: do an ordinary scribe's different abbreviable words lean together on a page?

**Verdict: control-failed.** The power forecast, made from counts alone, missed its bar: 906 of 1,000
planted copies have `p` below .01, where 970 are needed. No manuscript was scored, so the question is
open. The test would reach 97% if the two sets' page leans correlated at about .35 in place of .3.

Issue #1361. Method and rule: [plan.md](plan.md), pushed before any value it judges. Only real
manuscripts are counted. Nothing is decoded.

![Power against the planted correlation](t1755.svg)

## Deciding values

11 manuscripts, 1,455 scored pages of 1,815, in 16 manuscript, scribe and work groups.

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Size check, set leans independent | 11 of 1,000 | at most 20 | passed |
| Power forecast, set leans correlating at .3 | 906 of 1,000 | at least 970 | **missed** |
| Positive control | not run | at least 18 of 20 | |
| Pooled `p` | not computed | below .01, above .05 | |

The bisection gives 966 copies at a correlation of .344 and 974 at .349 (`bisect.json`).

## The word sets and pages

Each manuscript's twin words, ranked by mid-line tokens, alternate between the two sets
([sets.json](sets.json)). Each scored page's tokens and `V` per set are in [pages.json](pages.json).

## Where the power goes

From the page counts alone, by a linear approximation (`weight.json`, not deciding). The expected
statistic lies 3.8 null standard deviations up, and 3.3 without H1. That predicts power near 92%, close to
the 906 simulated.

| ID | Scored pages | Share of signal | Share of noise variance |
|---|---:|---:|---:|
| H12 | 441 | 27.1% | 25.5% |
| H1 | 121 | 21.2% | 21.2% |
| H13 | 184 | 18.8% | 15.9% |
| H11 | 107 | 11.8% | 10.2% |
| H5 | 81 | 9.9% | 8.3% |
| H4 | 116 | 6.5% | 6.4% |
| H3 | 75 | 1.9% | 2.8% |
| H9 | 64 | 1.6% | 2.4% |
| H7 | 247 | 0.7% | 6.7% |
| D1 | 18 | 0.3% | 0.6% |
| D4 | 1 | 0.0% | 0.0% |

## A choice in the plan decides this verdict

The issue asks for "a page lean shared by both sets with correlation .3" without saying where it is
planted.

| Reading | Copies with `p` below .01 | Forecast |
|---|---:|---|
| Leans planted through the labels (the plan, decides) | 906 of 1,000 | missed |
| `z` itself correlating at .3, as T1752's forecast planted it | 1,000 of 1,000 | would pass |

The plan fixed the first before any run. The second was computed after the forecast, from counts alone
(`zplant.json`). It is the stronger effect: a page's `z` also carries its own sampling noise, which the two
sets do not share, so leans correlating at .3 give `z` correlating well below .3 on thin pages.

The verdict follows the plan. A follow-up that takes the second reading would be choosing it after seeing
that it passes.

## What this does not show

* Anything about whether the shared lean is ordinary. No `z` of either set was computed from the real
  labels, and no product of them.
* That the data cannot answer. The miss is 64 copies, and it rests on a lean of SD .6 log-odds, taken from
  T1736's plant.

The observed values are still unseen. A follow-up can fix a new design before reading them, knowing the
counts and the forecasts above.

## Notes on the plan and the brief

* The assignment message says to run the positive control first. The issue puts the size check and the
  forecast ahead of it and stops at a missed forecast, so the control was not run.
* The assignment message names the IVTFF files as the loader. The corpus is T1736's medieval manuscripts,
  so no IVTFF file is read.
* The issue says "page order as T1752". The statistic pairs two sets on one page, so no order enters it.
* The plan takes each twin's share within scribe and work. The manuscript-wide reading was to be reported
  beside the score, and nothing was scored.
* No bar was changed.

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, at most 2 processes. `<dl>` is
`~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1755.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1755_run.sh counts <dl> results/t1755 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1755_run.sh size <dl> results/t1755 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1755_run.sh forecast <dl> results/t1755 <scratch>` | 0 |
| `python3.14 -B -s scripts/t1755_weight.py results/t1755` | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1755_bisect.py <dl> results/t1755` | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1755_zplant.py <dl> results/t1755` | 0 |
| `python3.14 -B -s scripts/t1755_plot.py` | 0 |
| `sh scripts/t1755_repeat.sh <dl> <scratch>` | 0 |

The repeat makes `sets.json`, `pages.json`, `size.json`, `forecast.json`, `weight.json`, `bisect.json` and
`zplant.json` again under `PYTHONHASHSEED=1`. All seven are byte-identical. No value depends on set order.
The loader checked every hash in T1616's `SHA256SUMS` on each run that read the corpus.
