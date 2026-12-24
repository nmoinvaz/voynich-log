# T1718 plan: does an independent recount reproduce T1712's shared stroke lean?

Issue #1323. Independent recount of T1712 (issue #1317). Python 3.10 standard library, one process at
below-normal priority (set inside the script). No decoding. Written and pushed before any count it
judges.

## What I have read, and what I have not

Read before this plan: the `results/t1712/`, `results/t1696/` and `results/t1679/` README.md and
plan.md, and the T1679, T1696, T1712 and T1718 rows of `tasks.csv`. Also `results/t1679/t1639_pairs.md`
(the twin lists, an input), `results/t442/t442b_tables.json` (the `GC2a` glyph table, an input) and
the data digests the T1679 plan prints.

**Not blind in one respect.** The reports print the target's values (574 products, 1.042, .932, the
gate counts), so the observed values and the gate counts are known. What I have not seen is any
`t1712*`, `t1696*` or `t1679*` script, and no JSON result file of those three folders.

**Earlier code of mine reused (disclosed).** The line loader (`words_of`, `load`) and the
conditional-draw idea come from my T1677 recount of T1669 (`scripts/t1677_recount.py`). To write
that, I read `t1663.py`, `t1600.py`, `t442_ivtff.py` and `t442_load.py` in that task. So the
`P`-locus, `@`/`+` locator, `?`/`!` drop and 4-word rules come from reviewed code that I read
earlier, not from the reports of this task. The unstated-steps table in the README says which.

## Rows that decide, and tolerances

Deciding file: `IT2a`. `GC2a` is exploratory and is reported with the same rules, but it does not
decide.

| Row (`IT2a`) | Target | Rule |
|---|---|---|
| Lines read, mid-line tokens | 3,833 and 25,726 (`t1639_pairs.md`) | exact |
| Pooled mid-line count of each of the 24 listed words | the table's | exact, every word |
| Twins kept | 12 `e`, 8 `i` after dropping `aiiin`/`aiin` | exact |
| Cells with summed V >= 1 | 323 | exact |
| Products | 574 (440 `e`, 134 `i`) | exact |
| Page-and-class units, pages | 71 (40 `e`, 31 `i`), 48 | exact |
| Observed mean product | 1.042 | my value rounds to the same 3 decimals |
| `e` mean / `i` mean | .533 / 2.714 | same, 3 decimals |
| Currier A / B mean, units | -.015 (2) / 1.050 (69) | same, units exact |
| Null mean of the statistic | -.003 | draw rule below |
| Null q99 / largest | .222 / .394 | draw rule below |
| p of the mean product | .0001 (0 of 10,000) | pooled-p rule below |
| Calibration (independent leans), p < .01 | 0 of 20 | share rule below, and my count <= 1 |
| Forecast (shared +-.6), p < .01 | 1,000 of 1,000 | share rule below, and my count >= 970 |
| Positive control (shared +-.6), p < .01 | 20 of 20 | share rule below, and my count >= 18 |
| Call | supported | follows if p < .01 and all three gates pass |

`GC2a` rows (not deciding): 686 products and 77 units, mean .932, null mean -.007, q99 .212, largest
.368, p .0001, gates 0 of 20, 1,000 of 1,000, 20 of 20. Also reported: the T1696 other reading of the
statistic (mean over page and class: 1.126 `IT2a`, 1.318 `GC2a`), and the `IT2a` size count (7 of
1,000 independent copies below .01, 47 at or below .05, median -.003, largest .232). The size count is
not deciding in T1712 and is not here.

Tolerances for draw-based values (the target ran 10,000 draws, 1,000 forecast copies, 20 copies per
arm, 1,000 size copies):

* **Gate counts and shares.** A count `a` of `n` against the target's `b` of `n` matches if
  `|a - b| / n <= 4 sqrt(2 pbar (1 - pbar) / n) + .5 / n`, with
  `pbar = (a + b + 1) / (2 n + 2)`. The bar of the gate (at most 1, at least 970, at least 18) must also
  be met by my count.
* **p at the floor** (0 hits of 10,000 in either run): the same formula with `n` = 10,000 draws; a p
  within it of .0001 matches. Otherwise `SE = sqrt(p (1 - p) / 10,000)` of each, tolerance
  `4 sqrt(SE_a^2 + SE_b^2) + .00005`.
* **Null mean.** SE of each mean = SD of my 10,000 draws over 100 (I have no SD for the target and use
  mine for both). Tolerance `4 sqrt(2) SD / 100 + .0005`.
* **Null q99.** SE = `sqrt(.01 x .99 / 10,000) / f`, where `f = .01 / (q99.5 - q98.5)` from my draws,
  used for both runs. Tolerance `4 sqrt(2) SE + .0005`.
* **Null largest.** Exponential tail: `beta = (q99.9 - q99) / ln 10`, `SE = 1.2825 beta`, used for both.
  Tolerance `4 sqrt(2) SE + .0005`.
* **Exact values** (counts, cells, products, exact expectations, E and V): equal. Mean products:
  equal when rounded to the printed 3 decimals.

A value outside its tolerance is a failure. A failure of a deciding row makes the verdict **refuted**
with the concrete case. Rows not listed as deciding are reported and named if they differ.

## What I rebuild, and my choices

"Choice" marks a step the reports leave open. All are listed in the README's unstated-steps table
with the measured effect where I tested a toggle.

* **Loader.** `IT2a` read as written, `GC2a` rendered to EVA with the T442b table. Locus lines
  `<page.n,<locator><type>...>` with locator `@` or `+` and type `P`. Words split on `.` and `,`;
  `<->` and `<~>` are gaps; `[a:b]` takes the first reading; apostrophes dropped; braces kept
  (T1679 ran after T796). A word with `?` or `!` (or an unmapped `GC2a` unit) is dropped. A line
  needs 4 kept words. Page = the IVTFF page id. Language = `$L` of the page header, `?` if missing.
  Choice: braces keep or delete, and whether a dropped word leaves its place, are tested against the
  published counts; the setting that reproduces them is judged, and the other is reported.
* **Twins.** From `t1639_pairs.md` for the same file, dropping `aiiin`/`aiin` (the T1679 plan says
  so). The longer form is A. 12 `e` and 8 `i` twins per file.
* **Token, stratum.** A kept word not first or last of its line, a side of a twin. Fifth of the line
  `5 i // (n - 1)` for word `i` (from 0) of `n` kept words. Stratum: language x class x twin x fifth.
* **Cell.** A page, a class and a twin. `O` = longer forms, `E = sum n K / N`,
  `V = sum n (N - n) K (N - K) / (N^2 (N - 1))` over the twin's strata, exact fractions. Kept with
  `V >= 1`. `z = (O - E) / sqrt(V)`.
* **Statistic.** Mean of `z_j z_k` over every unordered pair of distinct twins of one class on one
  page, pooled over pages and classes (every product weighs the same).
* **Null.** 10,000 draws. In each, the cell `z` of one twin in one language are permuted among that
  twin's cells in that language (`random.shuffle` per twin and language, in sorted order),
  `random.Random(1712)` once per file. Choice: all of a twin's cells take part. Every manuscript of a
  file, real or made up, meets the same 10,000 permutations. One-sided:
  `p = (1 + draws with statistic >= observed - 1e-9) / 10,001`. q99 is the 9,900th smallest.
* **Made-up manuscripts.** Within each stratum the labels are redealt with each token's odds of the
  longer form multiplied by `exp(lean)`, keeping `N` and `K`. Drawn as independent Bernoulli trials
  with odds scaled by one common factor so the expected total is `K`, redrawn until the total is `K`.
  Independent plant: one lean per page, class and twin, `gauss(0, .6)`. Shared plant: one lean per
  page and class, +.6 or -.6 by a fair coin, added to every twin of the class on the page. Cells, `E`
  and `V` stay those of the manuscript (they depend on counts only).
* **Seeds (mine, the stream differs from the target's):** calibration `Random(17121)`, forecast
  `Random(17122)`, positive control `Random(17123)`, size `Random(17124)`. The target's seeds are in
  its plan; its draw order is not, so my draws differ from its even where the seed is the same.

## Gates, in order

1. Calibration, 20 independent copies: at most 1 with p < .01, else **control-failed** and nothing
   more runs.
2. Forecast, 1,000 shared copies: at least 970 with p < .01, else control-failed.
3. Positive control, 20 shared copies: at least 18 with p < .01, else control-failed; the manuscript
   is not scored.
4. Only then the manuscript's `O`, `z`, statistic and p.

The `cells` phase (token counts, strata, `E` and `V`) is committed first; it holds no `O`. The gates
are committed before the score. `GC2a` runs the same gates and a `GC2a` gate failure drops only
`GC2a`.

## Verdict rule

**supported** if every deciding row matches within its tolerance, the three `IT2a` gates pass, and the
call (supported, p < .01) follows. **refuted** if a deciding row fails, with the concrete case.
**undecided** if a check cannot run (a digest mismatch, a table missing, no page with two qualifying
twins). No tolerance changes after a value is seen.

## Reproducibility

Two full runs, `PYTHONHASHSEED=0` and `PYTHONHASHSEED=4`, run without `-I` or `-E`, compared with
`cmp`. Seeds 1 to 3 on the `cells` and `score` phases only. Every order in the script is sorted, so no
value should depend on hash order; the runs test that.

```
python3 -B -s scripts/t1718_recount.py cells  <dl> <out>
python3 -B -s scripts/t1718_recount.py gates  <dl> <out>
python3 -B -s scripts/t1718_recount.py score  <dl> <out>
python3 -B -s scripts/t1718_recount.py size   <dl> <out>
python3 -B -s scripts/t1718_compare.py <out>
```

`<dl>` is the data folder (`../../voynich-log/dl/ivtff` from the worktree). No home path is written to
any file.
