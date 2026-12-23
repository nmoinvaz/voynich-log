# T1692: does an independent recount reproduce T1678's paragraph lean within the page?

**Verdict: supported.** Every deciding value of T1678 reproduces from its stated rule, and the gate
outcomes and the call (supported, p = .0001) follow. 101 checks, 0 fail (`checks.csv`). The recount
does not test whether the inference (paragraphs lean differently) is right, only that the logged values
follow from the rule. T1678's own limits (drift, neighbor words, first lines) are unchanged.

The recount was written from the supplied plans and READMEs of T1678, T1671, T1663 and T1600 and the
three `tasks.csv` rows. The reviewed scripts and `results/t1607/pairs.json` are not in the worktree, so
none was read, run or imported, and the twin lists were rebuilt from T1600's rule. `blind.csv` was
written by the same report step that made `checks.csv`, before any reviewed script could have been
read, since none was available.

## Deciding values (`IT2a`)

| Value | T1678 | Recount | Tolerance | Result |
|---|---:|---:|---:|---|
| Paragraph x pair cells (V at least .5) | 532 | 532 | exact | pass |
| Pages holding cells | 62 | 62 | exact | pass |
| Paragraphs holding cells | 289 | 289 | exact | pass |
| Twin memberships in cells | 6,940 | 6,940 | exact | pass |
| Twin memberships in strata | 14,092 | 14,092 | exact | pass |
| Mid-line twin tokens, in two pairs | 9,642, 4,450 | 9,642, 4,450 | exact | pass |
| Twins per pair (ch/sh, o/qo, t/k) | 19, 23, 25 | 19, 23, 25 | exact | pass |
| Observed mean z² | 1.277 | 1.277228 | exact to 3 decimals | pass |
| Null 99th percentile | 1.140 | 1.1437 | ±.0156 | pass |
| Forecast above the null 99th, of 1,000 | 996 | 993 | ±13.7 | pass |
| Positive control, of 20 | 20 | 20 | ±4.4 (pooled SE) | pass |
| Unplanted arm, of 20 | 2 | 0 | ±7.0 (pooled SE) | pass |
| p of the mean z² | .0001 (0 hits) | .0001 (0 hits) | ±.00045 (pooled SE) | pass |
| Gates: forecast at least 970, control at least 18 | met | met | same outcome | pass |
| Call | supported | supported | same | pass |

`GC2a` (cells 596, mean z² 1.271, p .0001, forecast 992 against 997, control 20 of 20, unplanted arm
0 against 1) and all group rows (pair, language, first and later paragraphs: cells and mean z² exact,
p within tolerance) also pass. See `checks.csv`. T1671's cell counts at V of 2 or more (29, 16, 18,
1,044 in `IT2a`; 24, 10, 16, 716 in `GC2a`) also reproduce.

| Mean z² | `IT2a` T1678 | `IT2a` recount | `GC2a` T1678 | `GC2a` recount |
|---|---:|---:|---:|---:|
| Null median | 0.999 | 0.9987 | 0.999 | 1.0000 |
| Null 99th percentile | 1.140 | 1.1437 | 1.130 | 1.1340 |
| Null largest | 1.216 | 1.2383 | 1.231 | 1.2004 |
| Planted lowest, median, highest | 1.102, 1.337, 1.565 | 1.041, 1.335, 1.587 | 1.111, 1.317, 1.546 | 1.095, 1.316, 1.543 |
| Observed | 1.277 | 1.2772 | 1.271 | 1.2713 |

## Draw-based values

My draws cannot follow T1678's random stream, since the plant sampler is written differently (see
the table below), so these are judged by the plan's tolerance, with the draw counts of the plans
(10,000 deals, 1,000 forecast copies, 20 control copies, 20 unplanted copies). The tolerance for each
row is in `checks.csv`.

* The unplanted arm is the one row that differs in sign of surprise: T1678 got 2 of 20 (`IT2a`) and 1
  (`GC2a`) above the 99th percentile, the recount 0 and 0. Both are inside tolerance. A 1% rate gives
  .2 expected, so T1678's 2 is a chance run, not a pattern the recount shares.
* The forecast gap (996 against 993) comes from the draws. Both clear 970.

## Unstated steps

Each is a reading of the rule where the plans leave the step open. All numbers reproduce under these
readings. None was varied, because every count already matched exactly. The reviewed code was not
available to compare conventions.

| Step | Reading used | Effect |
|---|---|---|
| Twin lists | rebuilt from GC2a mid-line type counts, each side at least 30 (T1600) | 19, 23, 25 twins; `IT2a` memberships equal T1678's |
| Glyph units for t/k | `cth ckh cph cfh ch sh` single units; `cth` reads `ckh`, `t` reads `k` | affects which t/k twins exist; list matches in size |
| o/qo and ch/sh forms | `q` + word; `sh` + word minus `ch` | none found otherwise |
| A word in two twins of one pair | none occurs (0 words) | moot |
| A word in two pairs | counts once in each pair | 4,450 tokens, matches T1663 |
| Currier language | the file's own `$L` of the page header, missing is `?` | all cells fall in A or B (28 + 504) |
| Paragraph | `<%>` to `<$>` over every `P*` locus of a page; no mark out of order, no counted line outside a paragraph | 772 and 775 paragraphs |
| First paragraph | first `<%>` on the page, whether or not it holds cells | 86 first-paragraph cells |
| `{ } [ ] '` markup | none in `IT2a` or `GC2a` (counted) | loader question moot |
| `fRos` | in, as T1600's plan says; `GC2a` has 11 `P` loci there (`Pb`), `IT2a` has none | `GC2a` counts reproduce with it in |
| Plant sampler | conditional law of independent labels with odds e^±.6 given the stratum total, drawn as a noncentral hypergeometric split, then dealt uniformly | same law as "redraw until total is K"; not the same stream |
| Plant sign | one fair coin per paragraph over all paragraphs, shared by its pairs | as the plan |
| Null deal | `random.sample` of the stratum's labels over the cell tokens; 99th percentile is the 9,900th smallest | as the plan |
| Percentile and tolerance SE | formulas in `plan.md` | mine, fixed before the count |

The plans do not name the twin rule for `IT2a` or give `results/t1607/pairs.json`'s content. That is
a gap for a reader without the file: the rule is in T1600's plan, and T1663 says both files use the
`GC2a` lists. It is a plan defect, not a failing check.

## Runs

| Command | Result |
|---|---|
| `bash scripts/t1692_run.sh DL <work> 1` | 101 checks, 0 fail, 38 s |
| `bash scripts/t1692_run.sh DL <work> 2` | byte-identical to the first in all 9 files (`repeat.log`) |
| cells phase under `PYTHONHASHSEED` 0, 3, 4 | identical to the first |

Python 3.13 (not 3.10), standard library, `nice -n 10`, at most 4 processes. The solver is not used.
No value depends on hash order: every set and dict is sorted before use.

## Files

* `plan.md`: rule and tolerances, written before any count (its Commands section and one table typo
  were corrected afterward; no tolerance changed).
* `checks.csv`: every check with the target's line in the reviewed README, tolerance and result.
  No failing case.
* `blind.csv`: the deciding rows.
* `summary.json`: null and planted quantiles, counts, p per group.
* `cells_*.json`: counts and each entering cell (page, paragraph, pair, tokens, O, E, V, z).
* `plant_*.json`: planted and unplanted statistics.
* `repeat.log`: the two-run comparison.
* `scripts/t1692_recount.py`, `t1692_report.py`, `t1692_run.sh`.
