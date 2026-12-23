# T1351: recount of T159 (first-line vocabulary)

**Verdict: supported.** All 50 checks pass under T159's code conventions, and the five calls follow:
the four Voynich rows are distinct (p .005) and the Latin control is not.

The match depends on steps the report and task row leave open. Under the plan's own reading the calls
also hold, but the values differ.

| Row | T159 JS / null / p | Recount, code conventions | First pass, plan's reading |
|---|---|---|---|
| Latin control | .207 / .209 / .771 | .207 / .209 / .841 | .258 / .259 / .627 |
| Voynich A, all | .429 / .326 / .005 | .429 / .326 / .005 | .439 / .342 / .005 |
| Voynich A, no p or f | .383 / .309 / .005 | .383 / .309 / .005 | .382 / .319 / .005 |
| Voynich B, all | .324 / .232 / .005 | .324 / .232 / .005 | .333 / .247 / .005 |
| Voynich B, no p or f | .269 / .213 / .005 | .269 / .213 / .005 | .273 / .224 / .005 |

- JS values match line 46 of the report to 1e-12.
- Null means and p use the recount's own seed, 1351, and match within the stated tolerances.
- With T159's seed, 4, the recount gives all 15 values on line 46 within 2e-14, p .771 included.

## Unstated steps

Each effect is measured by putting the plan's step back, alone. See unstated.csv for all five rows.

| Step | T159's code | Effect of the plan's step instead |
|---|---|---|
| Lines 2 on | drop their first word too | A .429 to .435, B .324 to .331 |
| Latin source and layout | Bible, 60,000 words, 1,499 paragraphs | Latin .207 to .262 |
| Words kept | a-z only | A .429 to .433, B .324 to .327 |
| `p` or `f` | glyph p or f only, cph and cfh words stay | A .383 to .370, B .269 to .262 |
| Paragraph start | `<%>`, `@` locator or new page | B .3240 to .3234 |
| Pages | f-numbered only, no fRos | B .3240 to .3241 |
| `<~>` | joins words | B .3240 to .3239 |
| Seed | 4, one per row | draws only |

The plan's choices for locus types, `[a:b]`, commas, `<->`, log base 2 and the p formula matched.

## Text slips in T159's files

1. results/t156_161.md:42 and :44, tasks.csv:160 and findings.csv:162 say words holding p or f were
   removed. scripts/t156_161.py:113 tests glyphs, so cph and cfh words stay: 83 first-set and 57
   later-set tokens in A, 71 and 30 in B. Removing them too gives A .370 (null .304) and B .262
   (.211), p .005 both, so the finding holds (platform.json; not deciding).
2. tasks.csv:160 says "first lines (first word excluded) vs lines 2+". scripts/t156_161.py:120 also
   drops the first word of every later line.

## Independence and setup

- Before commit 9a863c9a, the only project records read were the T159 report section, task row,
  F161 and issue #954, besides the input data under dl/. I have no memory of T159's code from an
  earlier task.
- The second pass is my own code with T159's conventions. No T159 script or import was run.
- T159 read voynich_20261028/data/ZL3b-n.txt, which is not in this checkout. The recount used
  ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt; the exact JS match covers the difference.
- Run on the Mac mini with python3.14, as the coordinator asked. The issue body names
  surface-laptop-4 and Python 3.10.

## Commands

All from the worktree root. Each script ran twice, the second time into a scratch folder.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1351_recount.py results/t1351/own.json` | 0, 0 |
| `nice -n 10 python3.14 -I -B scripts/t1351_checks.py results/t1351` | 0, 0 |
| `cmp` of own.json, coded.json, checks.csv, unstated.csv and platform.json against the reruns | 0 |

The seed 4 comparison above is the last row of unstated.csv.
