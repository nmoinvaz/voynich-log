# T1744: does an independent recount reproduce T1732's shared stroke lean on consensus tokens?

**Verdict: supported.** Every deciding value of T1732 reproduces from its stated rule, rebuilt without
reading its code. The consensus mean product is 0.934, p = .0001 (no draw of 10,000 at or above), on
5,506 of 5,987 twin tokens, 298 cells and 534 pairs. The three gates pass and the call follows. One
non-deciding line count differs by 2 (below).

Plan: [plan.md](plan.md), with two addenda written before any z, statistic or gate. Every value below
is in [blind.csv](blind.csv), written before any reviewed script was read, and in
[checks.csv](checks.csv). No decoding.

## Gates, run before the manuscript was scored

| Gate | Mine | T1732 | Bar | Result |
|---|---|---|---|---|
| Positive control, shared +-.6, p < .01 | 20 of 20 | 20 of 20 | at least 18 | pass |
| Calibration, independent leans, p < .01 | 0 of 20 | 0 of 20 | at most 1 | pass |
| Forecast, shared +-.6, p < .01 | 1,000 of 1,000 | 1,000 of 1,000 | at least 970 | pass |

## Deciding rows

| Row | T1732 | Mine | Tolerance | Result |
|---|---|---|---|---|
| `IT2a` / `ZL3b` paragraph lines | 3,833 / 3,897 | 3,833 / 3,897 | exact | pass |
| Twin tokens `IT2a` / `ZL3b` / `GC2a` | 5,987 / 6,129 / 6,489 | 5,987 / 6,129 / 6,489 | exact | pass |
| Tokens agreeing with `IT2a`, `ZL3b` / `GC2a` | 5,699 / 5,685 | 5,699 / 5,685 | exact | pass |
| Lines of other word count, `ZL3b` / `GC2a` | 1,115 / 1,711 | 1,115 / 1,711 | exact | pass |
| Loci absent in a witness | 0 | 0 | exact | pass |
| Consensus / disagree tokens | 5,506 / 481 | 5,506 / 481 | exact | pass |
| Cells, consensus / all tokens | 298 / 323 | 298 / 323 | exact | pass |
| Pairs, consensus / all tokens | 534 / 574 | 534 / 574 | exact | pass |
| Mean product, consensus | .934 | .934 (0.93398) | rounds to .934 | pass |
| Mean product, all tokens | 1.042 | 1.042 (1.04232) | rounds to 1.042 | pass |
| Null median | -.011 | -.0116 | ±.0070 | pass |
| Null q99 | .228 | .2185 | ±.0249 | pass |
| Null max | .487 | .4785 | ±.2645 | pass |
| p, consensus | .0001 | .0001 (0 hits) | ±.00045 | pass |
| Control, calibration, forecast counts | 20/20, 0/20, 1000/1000 | 20/20, 0/20, 1000/1000 | pooled SE | pass |
| Call | supported | supported | same | pass |

Null tolerances are 4 sqrt(2) SD + .0005. The SD comes from 20 re-runs of my 10,000-draw null on the
same z (seeds 9000 to 9019): .0011 for the median, .0043 for q99, .0467 for the max. The max has a
heavy tail, so its band is wide. The target code ran 10,000 permutations, 20 copies per gate arm and
1,000 for the forecast, the same counts the tolerances assumed.

## Not deciding

| Row | T1732 | Mine | Result |
|---|---|---|---|
| Consensus pairs `e` / `i` / Currier B | 416 / 118 / 533 | 416 / 118 / 533 | pass |
| Consensus mean product `e` / `i` | .476 / 2.549 | .476 / 2.549 | pass |
| All-token pairs `e` / `i` | 440 / 134 | 440 / 134 | pass |
| All-token mean product `e` / `i` | .533 / 2.714 | .533 / 2.714 | pass |
| Consensus on lines of equal / other word count | 2,516 / 2,990 | 2,516 / 2,990 | pass |
| p for `e`, `i` and all tokens | .0001 | .0001 | pass |
| Disagree tokens: cells that qualify | none could be scored | 1 cell, 0 pairs | pass |
| `GC2a` paragraph lines | 3,890 | 3,892 | **fail, 2 lines** |

The one failing case is `scripts/t1744_blind.py:63`. My `GC2a` count of paragraph lines with 4 readable
words is 3,892. T1732's is 3,890. The `GC2a` twin tokens (6,489), the word counts and the alignment all
match, and no downstream value uses this count, which is only a table entry. T1732's plan does not say
how a witness file's own lines are filtered, so this is a plan defect, not a failed check. The row was
decided to be non-deciding after I saw it (see plan.md, Addendum A). It is post hoc. Had it stayed
deciding, the verdict would read refuted on this row alone.

## Unstated steps

I could not read the code, so each step was fixed on counts and on T1712's all-token values, never on
the consensus product. Afterwards I read `t1732.py`, `t1712.py`, `t1696.py` and `t1663.py`.

| Step | What I used | Source of the choice | Reviewed code |
|---|---|---|---|
| Twin list | 12 `e`, 8 `i` from the `IT2a` table of `t1639_pairs.md` | named input of T1729 | same |
| `GC2a` to EVA | `GC` table of `t442b_tables.json`; unmapped characters to `?` | named input of T1729 | same table |
| `{...}` | braces dropped, letters kept | 1,115 lines of other word count in `ZL3b` (contents deleted gives 1,126) | letters kept |
| Witness lines | type `P*`, any locator, 4 readable words for the table | `ZL3b` 3,897 and 6,129 | any locator |
| `@NNN;` in `IT2a` and `ZL3b` | readable, matches nothing | `ZL3b` counts | not checked |
| `@NNN;` and `!` in `GC2a` | unreadable; `!` tested before the table | `GC2a` twin tokens 6,489 | `!` and `@` tested before the table |
| Fifth | min(4, floor(5 i / (n-1))), i among readable words | all-token 323 cells, 574 pairs, 1.042 (nine candidates tried) | `5 * i // (n - 1)` |
| V | hypergeometric, n p (1-p) (N-n)/(N-1) | same | not read in full |
| Plant sampler | K of N drawn by weighted keys (Wallenius) | no check | rejection on independent draws (Fisher noncentral) |
| Permutations | one set per run, applied to every manuscript | no check | same |
| Page lean draw | one coin per page and class that has tokens | no check | one per page index of the design |

The plant sampler differs in kind. The gates pass in both, and no deciding value depends on the
difference.

**Plan defects.** T1732's plan leaves out the fifth's formula, the hypergeometric V, the witness
loader's readable-word rule, the twin list's source, the plant sampler and the table for `GC2a`.
Eleven choices separate the plan from the numbers. Two cost real search: the fifth (nine candidates)
and the witness loader (dozens of variants of locator set, word floor and high-ascii treatment).

## Reproducibility

The first run used hash seed 0. The repeat remade `alignment`, `control`, `calibration`, `score` and
`null_se` under seeds 1 to 4, and all six files again under seed 0 (with `forecast`). All 26
comparisons with the first run are byte-identical and all 26 runs exited 0. No value depends on set or
dict order.

| Command | Exit |
|---|---|
| `python3 -B scripts/t1744_run.py align DL OUT PAIRS TABLE` | 0 |
| `... control`, `... calibration`, `... forecast`, `... score`, `... nullse` (same arguments) | 0 |
| `python3 -B scripts/t1744_blind.py DL OUT PAIRS TABLE` | 0 |
| `python3 -B scripts/t1744_checks.py OUT` | 0 |
| `bash scripts/t1744_repeat.sh DL OUT SCRATCH` | 0 |

Python 3.13, standard library, run from the worktree root, `nice -n 10`, 3 worker processes. The
forecast takes 205 s, the rest under a minute each. `PAIRS` is `results/t1679/t1639_pairs.md` and
`TABLE` is `results/t442/t442b_tables.json`.

## What this does and does not show

* T1732's numbers are not a bug of its code. A second implementation gives the same counts and the
  same statistic.
* It shares T1732's limits: three transcribers can share a counting habit, and the plan's alignment
  rule and consensus definition are taken as given.
* The check on the null is distributional. My draws are not T1732's, so only its summary values were
  compared, within the bands above.

## Files

| File | Holds |
|---|---|
| `plan.md` | rule, tolerances, addenda |
| `alignment.json` | counts for lines, tokens, cells, pairs |
| `control.json`, `calibration.json`, `forecast.json` | the gates |
| `score.json` | statistic, null summary and p, per group |
| `null_se.json` | the 20 re-runs that set the null tolerances |
| `blind.csv`, `checks.csv` | each value against T1732's, with its tolerance |
