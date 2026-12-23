# T1504: recount of T627

## Verdict: supported

All 35 deciding values match. The power gate fails, both calibrations pass, and the call follows: control-failed, labels
not scored. No label word was tested for found or not found here.

| Value | T627 | Recount, code seeds | Recount, own seeds |
|---|---:|---:|---:|
| Label tokens / pool / running o-words | 964 / 32,280 / 6,862 | same | same |
| Label o tokens / o one-offs | 513 / 323 | same | same |
| Established share, running o-words | 54.1% | 54.1% | 54.1% |
| 30% plant found, tokens / one-offs (of 20) | 12 / 20 | 12 / 20 | 12 / 20 |
| Smallest share at 18 of 20 in both | 55% | 55% | 55% |
| First infeasible share | 65% | 65% | 65% |
| Calibration, halves / one-offs (of 1,000) | 41 / 23 | 41 / 23 | 44 / 28 |

With the code's seeds all 280 fields of the 40 trial records in `controls.json` are equal. Own seeds
(the recount's own trial and calibration draws) are the independent check of the draws, and all 35 deciding rows pass there too.
The null samples use Random(627), which the plan states, so they are the same in both.

Judged under the committed loader (letters inside braces kept). It is the one the logged values need. With those letters
deleted: 969 label tokens, pool 32,365, 30% plant 12 and 19, no share reaches 18 of 20 (60% already infeasible),
calibration 62 and 26. The call is the same.

## Blind pass

`recount_committed.json` and `recount_old.json`, committed before any forbidden script was opened past its docstring.
It did not match: 1,103 label tokens (rosettes page kept), so the set sizes and several draw values differ. Its 30%
gate failed too (11 and 19), no share reached 18 of 20, and its halves calibration (12, or 253 with braces deleted) failed
the 2-8% window because it used one fixed split. See `unstated.csv` for each step.

## Text slip

`results/t627/t627.md:43-44` says "About half the planted words are 2-3 glyph words whose remainder can never be
established, in the planted and natural sets alike." At 30% the recount finds 3.5% of planted words with 2-3 glyphs and
15.5% of natural running o-words. Planting skips words whose o-form is a word, which removes most short ones. About half
of planted remainders are not established (established: 51%), which may be what was meant. The verdict does not depend
on this sentence.

The two failing rows of `checks.csv` are this claim. They are not deciding, and the width used for "about half" (10
points) was chosen at comparison time, not in the plan.

## What ran

Python 3.14, standard library, `nice -n 10`, one process. `D` is `dl/ivtff/ZL3b-n.txt`. All exit codes 0.

```
python3.14 -B -I scripts/t1504_recount.py D {old,committed} recount_{old,committed}.json
python3.14 -B -I scripts/t1504_recount.py D {old,committed} reviewed_{old,committed}_{own,target}.json {own,target}
python3.14 -B -I scripts/t1504_effects.py D effects.json
python3 -B -I scripts/t1504_checks.py results/t1504 results/t627/controls.json results/t1504/checks.csv
```

Each was run twice and compared with `cmp`; outputs are identical. The blind JSON files are reproduced by the final
script (extra fields aside). No step iterates a set, so hash seeds do not enter.
