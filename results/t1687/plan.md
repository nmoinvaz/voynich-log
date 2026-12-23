# T1687 plan: recount T1679's run-length page lean

Issue #1290. Committed before any count. No decoding: word forms and their places are counted.

## What has been seen

* `results/t1679/README.md` and `plan.md` (`runs/i1282-t1679`).
* `results/t1639/pairs.md` and `plan.md` (`runs/i1242-t1639`). `pairs.md` has the same bytes as the
  copy T1679 names (SHA-256 `c22b4149...`).
* `results/t1663/plan.md` (`runs/i1266-t1663`).
* The T1679, T1663 and T1639 rows of `tasks.csv`, and issue #1290.
* My own T1672 recount scripts (`runs/i1275-t1672`): `t1672.py` whole and the first 80 lines of
  `t1672_checks.py`.
* The auto-memory index lines shown at the start of the session, among them one line each on T1679 and
  T1663. No memory file on T1679, T1663, T1639 or T1653 was opened.

No T1679 script, log or JSON file has been opened. The session was cleared before this task, and I
recall no T1679 code.

## Runner and inputs

The issue names surface-laptop-4 and Python 3.10. The coordinator assigned a Mac mini and Python 3.14.
Standard library only, `python3.14 -I -B`, one process at `nice -n 10`.

| File | SHA-256 |
|---|---|
| `dl/ivtff/IT2a-n.txt` (decides) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `results/t1639/pairs.md`, read with `git show` | `c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e` |

## Parse steps

The code is my T1672 recount, extended. It imports nothing from T1600, T1639, T1663 or T1679.

1. Page header `<fN>` gives the page id and its `$` variables. Each foldout panel is its own page.
2. Locus `<page.n,XY>`: keep type `P*` with locator `@` or `+`.
3. Text: drop `<!...>`; turn `<->` and `<~>` into a word break; drop other `<...>` tags; keep the first
   reading of `[a:b]`; drop `{`, `}`, `'` and blanks, keeping what braces hold.
4. Split words at `.` and `,`. Drop empty words and words with `?` or `!`.
5. `GC2a`: render each word to EVA through the T442b `GC` table, one `@nnn;` code or character at a
   time. Drop a word with an unmapped one.
6. Keep lines with 4 or more words.
7. Check against `pairs.md`: line count, mid-line token count, and both counts of every listed twin,
   all exact. A miss stops the run.
8. Twins: the `pairs.md` list of the same file, less `aiiin`/`aiin`. The longer form is A. Class `e` or
   `i` follows the list's table.
9. Token: a mid-line word that is a side of a twin. Fifth: `5 i // (n - 1)`.
10. Stratum: (`$L` or `?`) x class x twin x fifth.
11. Cell: page x class. `E` = sum of `n K / N`, `V` = sum of `n (N - n) K (N - K) / (N^2 (N - 1))`, in
    exact fractions. A cell enters with `V >= 1`.
12. `z = (O - E) / sqrt(V)`. Statistic: mean `z^2` over the cells of the group. Groups: all, `e`, `i`,
    A, B and the four class x language groups.
13. Null: 10,000 permutations within strata, `random.Random(1679)`, one generator per file.
    `p = (1 + hits) / 10001`, hits at or above observed less 1e-9. 99th percentile: the 9,900th
    smallest.
14. Plant: a fair coin sign per page; within a stratum, A labels drawn from Fisher's noncentral
    hypergeometric with log-odds `+.6` or `-.6`, `N` and `K` kept. 1,000 forecast copies
    (seed 16791), 20 control copies (16792). Unplanted null arm: 20 redeals (16793). A copy passes
    above the null 99th percentile.
15. Held reading: the stratum also split by `$I` and `$H` (missing `?`), its own 10,000 permutations
    with seed 1679.
16. T1663 page score (for the correlations): the same code with the three pairs of my T1672 recount
    (`GC2a` twin lists for both files, derived from `GC2a` counts), cell page x pair, `V >= 2`.
17. Page scores: mean `z^2` of the page's cells; signed, `sum(O - E) / sqrt(sum V)`. Spearman with
    average ranks over pages that have both scores; A and B by the page's `$L`.
18. Overlap: run-length twin tokens whose word is also in a T1663 twin, over all run-length twin
    tokens.

## Tolerances

* **Exact:** line, token, cell and page counts, `O`, `E`, `V`, mean `z^2`, the count of cells with
  `|z| > 2`, overlap counts, and Spearman values, each to its last printed digit.
* **Draw-based counts and p values:** within `4 sqrt(SE_t^2 + SE_o^2)` plus half the last printed
  digit (half a copy for a count). `SE = sqrt(p (1 - p) / n)` with each run's own share. Where either
  run sits at 0, 1 or the floor, both take `pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2)`. T1679's
  p hits are `round(p x 10001 - 1)`. `n` is 10,000 permutations, 1,000 forecast copies and 20 control
  or null-arm copies, as the T1679 plan states, checked against its code after the counts are
  committed.
* **Draw-based order statistics** (null median, 99th percentile and largest; lowest, median and highest
  copies): `4 sqrt(2) SE` plus half the last printed digit. `SE` is from 1,000 bootstrap samples of
  the target's draw count, taken from a larger pool of my own: 100,000 permutations (seed 168701) and
  20,000 planted copies (seed 168702). The null arm draws from the permutation pool.
* A gate outcome (970 of 1000, 18 of 20) must be the same, and its count is also judged as above.

No value depends on set or dict order: every list that reaches a draw or an output is sorted or in file
order. `-I` ignores `PYTHONHASHSEED`, so the two runs compared with `cmp` take random hash seeds.

## Rows that decide, and the rule

Deciding, all from the hypothesis or T1679's deciding table:

| Row | T1679 |
|---|---|
| `IT2a` cells, pages | 177, 109 |
| `IT2a` mean `z^2`, all | 4.560 |
| `IT2a` null 99th percentile, all | 1.258 |
| `IT2a` p, all | .0001 |
| Forecast, control, null arm | 1000 of 1000, 20 of 20, 0 of 20 |
| `GC2a` mean `z^2`, all | 4.46 |
| `IT2a` mean `z^2`: `e`, `i`, Currier B, Currier A | 3.68, 5.49, 5.37, 1.51 |

* **supported:** every deciding row matches, both gates pass, and `p < .01` gives the same call.
* **refuted:** a deciding row, a gate outcome or the call fails, with the concrete case.
* **undecided:** a check cannot run.

Every other number in T1679's README is checked and reported in `checks.csv`. A miss outside the
deciding rows is reported as a slip and does not change the verdict by itself. Where T1679's code takes
a step this plan leaves open, it goes in `unstated.csv` and the numbers are judged under its
convention.
