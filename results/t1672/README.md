# T1672: recount of T1663's page lean with the word held fixed

**Verdict: supported.** All 21 deciding rows match, both gates pass, and the call follows. In `IT2a`
the mean squared page z is 3.544 on 311 cells, and none of 10,000 permutations reached it.

105 numbers and statements of T1663's README were checked. One fails: a sentence in its limits, which
does not decide.

## Deciding values (`IT2a`)

| Value | T1663 | Recount |
|---|---:|---:|
| Page x pair cells, pages | 311, 148 | 311, 148 |
| Mean z² | 3.544 | 3.544 |
| Null median | 0.998 | 0.999 |
| Null 99th percentile | 1.192 | 1.193 |
| Null largest | 1.312 | 1.325 |
| p (permutations at or above) | .0001 (0) | .0001 (0) |
| Forecast copies above the 99th percentile | 1000 of 1000 | 1000 of 1000 |
| Forecast lowest, median, highest | 1.805, 2.257, 2.827 | 1.786, 2.271, 2.832 |
| Control copies above the 99th percentile | 20 of 20 | 20 of 20 |
| Control lowest, highest | 2.001, 2.464 | 2.067, 2.519 |
| Mean z², section and hand held | 2.85 | 2.85 |

Each cell's `z`, token count and `V` also match T1663's JSON files, in both transliterations. The
twins rebuilt from `GC2a` are the 19, 23 and 25 lists of `results/t1607/pairs.json`.

## Text slip

`results/t1663/README.md:84-85` says "The per-pair values do not share tokens". They do. The 4,450
two-pair tokens named one line above are exactly what the per-pair values share:

| Pairs | Shared `IT2a` tokens |
|---|---:|
| o / qo and t / k | 4,171 |
| ch / sh and t / k | 279 |
| ch / sh and o / qo | 0 |

Probably meant: no per-pair value counts a token twice. Each pair's value is still above the largest
of its own permutations.

## Unstated steps

The loader, twins, strata, cells and `z` needed no change after T1663's code was read.
`unstated.csv` holds the full effects.

| Step | Blind choice | T1663's code | Effect |
|---|---|---|---|
| Median of an even number of draws | mean of the two middle | lower middle | below .00002 |
| Vowel count: words with `?` or `!` | dropped | kept | 181 to 182 pages; see below |
| Vowel count: page `fRos` | read | skipped | none |
| How the plant draws | exact Fisher probabilities | redrawn Bernoulli | same distribution |
| Order in which draws are used | my own | its own | within tolerance |
| Locus with no locator | rejected | accepted | none; cells identical |

The second step moves only the Spearman side reading, which does not decide. Kept words give T1663's
182 pages and its four values. The blind rule gave:

| ch/sh z from | Against e share | \|z\| against distance |
|---|---:|---:|
| `IT2a` | +.12 (T1663 +.12) | -.24 (T1663 -.22) |
| `GC2a` | +.08 (T1663 +.08) | -.26 (T1663 -.24) |

T1663's plan says its loader drops `?` and `!` words. It does not say that the vowel count keeps them.

## How it was judged

`plan.md` fixed the tolerances and deciding rows before any count. The counts were pushed (9fe15e61)
before T1663's code or JSON was read. IT2a holds no braces or alternative readings, so the older and
the committed loader rules give the same text.

No value depends on set or dict order: two runs, each with a random hash seed, are byte-identical.

The issue names another machine and Python 3.10. This ran on the Mac with Python 3.14, as the
coordinator asked. T1663's own commands were not rerun.

## Exposure

* Before the counts were pushed: T1663's README and plan, the T1607 and T1600 plans, the three task
  rows, the subjects of T1663's commits, the names of its files, and `t442b_tables.json`.
* The auto-memory index shown at session start, and six notes: `solver-latest-build-rule`,
  `use-latest-solver`, `recount-tolerance-issue-rule-decides`, `line-loader-skips-fros`,
  `macmini-jobs-get-paused` and `no-home-paths-in-commits`. No note on T1663, T1632, T1649, T1607,
  T1600 or T1645.
* This session has no memory of T1663's code.

## Commands

From the repository root, `nice -n 10`, one process. `<scratch>` is an empty folder.

| Command | Exit |
|---|---:|
| `cargo build --release` in `solver/` (standing rule; not used here) | 0 |
| `python3.14 -I -B scripts/t1672.py ~/Source/voynich-log/dl <scratch> --quick` | 1, then 0 |
| `python3.14 -I -B scripts/t1672.py ~/Source/voynich-log/dl results/t1672` | 0 |
| the same into `<scratch>`, then `cmp` of both `counts_*.json` | 0, 0, 0 |
| `python3.14 -I -B scripts/t1672_checks.py ~/Source/voynich-log/dl results/t1672 results/t1672` | 0 |
| the same into `<scratch>`, then `cmp` of `checks.csv` and `unstated.csv` | 0, 0, 0 |

The one exit 1 was a wrong expected list in the script's own self-test. It was fixed before any count.

## Files

* `plan.md`: tolerances and deciding rows.
* `counts_*.json`: the blind recount, with the order-statistic standard errors.
* `checks.csv`: every comparison.
* `unstated.csv`: the steps the texts left open.
