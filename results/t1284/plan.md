# T1284 plan (issue #887): T1282 with 20,000 exchanges

Written before any count of this task. `results/t1282/plan.md` applies in full, with the changes
below and no others: units, parse steps, statistic, exchange null, BH at .01, the 20% page cut,
both sets, the 200 draws, the seeds and the decision rule.

## Changes from T1282

| # | Setting | T1282 | T1284 | Where |
|---|---|---|---|---|
| 1 | Exchanges per test | 1,000, smallest p 1/1001 | 20,000, smallest p 1/20001 | `t1284_lib.py` `PERMS` |
| 2 | Plants per reading | 50 | 20 | `t1284_run.py` `PLANTS` |
| 3 | Plant pass mark | 40 of 50 | 16 of 20 | `t1284_run.py` `NEED` |
| 4 | Macer source | named `lecture_macer.tsv`, read `vers.tsv` | `vers.tsv`, sha256 ccbb4145e1e00f3f5a55259a47e661da39d514ebe53618eacf98f956db4c6b34 | unchanged code |
| 5 | Decimals of `p_bh` in the CSV files | 6 | 12 | `t1284_run.py` `fmt` |
| 6 | Processes | at most 2 | at most 4, at `nice -n 10` | the two runs go side by side |

Change 5 is a fix to my T1282 code, not a setting. The gate and the verdict read `p_bh` back from
the CSV, so 6 decimals could round a value just under .01 up to .01. No T1282 value was near
enough to be affected.

The scripts are copies of `t1282_*`. Apart from names and docstrings, the diff is rows 1, 2, 3
and 5. Input sha256 values were checked again and match `results/t1282/plan.md`.

## What T1282 already showed about the controls

The seeds are unchanged, so plants 0 to 19 are the same pages and heights as T1282's, and each
test's first 1,000 exchanges repeat T1282's. T1282 saw 0 hits for every planted word. A planted
word with 0 hits passes BH .01 once the family has fewer than 200 types, so control (a) is very
likely to pass. Macer had 4 types at T1282's smallest p. Whether it passes is not known.

## Limit of the non-herbal comparison, unchanged

19 non-herbal Currier A pages qualify, against 95 Herbal A pages, so each draw repeats pages. The
copies share heights, which the exchange does not mimic. This is expected to raise the number of
template types in a draw, and so to make `supported` harder to reach. It does not bear on
`refuted`.

## Order

Checks, plants, Latin controls, gate. The manuscript is scored only if the gate passes.

## Time estimate

To be added after timing one test.
