# T870: does an independent recount reproduce T854's e-run carryover?

**Refuted by the fixed rule, on one reading: IT2a's r does not reproduce.** Runs, pairs, mean product and the
placebo's pairs match T854 to the last digit in both readings. ZL's r and verdict reproduce. IT2a's r is .014982
against T854's .0153, which puts it under the .015 floor, so the call "supported" in IT2a does not follow.

Plan: `plan.md`, written before any check. Code: `scripts/t870_recount.py`, `scripts/t870_checks.py`
(nothing from `scripts/t854_*` is imported). Full rows: `checks.csv`.

## Results

| Quantity | ZL mine | ZL T854 | IT2a mine | IT2a T854 |
|---|---:|---:|---:|---:|
| e runs | 13,460 | 13,460 | 13,450 | 13,450 |
| Near pairs | 30,814 | 30,814 | 31,257 | 31,257 |
| Mean residual product | .00590043 | .00590043 | .00529089 | .00529089 |
| Placebo pairs | 26,446 | 26,446 | 26,782 | 26,782 |
| Shuffle mean (exact) | .003288 | .003313 | .003395 | .003350 |
| r (exact shuffle mean) | +.02053 | +.02033 | +.01498 | +.01533 |
| Placebo r (exact) | -.00480 | -.00479 | -.00762 | -.00795 |
| p (my 6,000 shuffles) | .0003 | .001 | .0025 | .003 |

Mean products agree to 1e-15. A second count by plain loops (no arrays) gives the same pairs and mean, as the
T854 README says of its own recount.

## Which shuffle mean

Exact: the expected sum of products over the expected pair count, where a pair of words ends 2 to 8 apart with
the chance that many place pairs make of all place pairs on a page. The rule averages per-shuffle ratios, which
differs by the ratio's bias. I estimated that bias from 6,000 shuffles with the first-order expansion as a
control variate: it is +3e-7 (ZL) and -7e-8 (IT2a) in r. So the exact mean is the reference, and the plain
Monte Carlo means (8,000 and 6,000 draws; se about .00006 each) scatter around it: IT2a .01504 and .01483.

## Where it fails

| Case | Where | What |
|---|---|---|
| IT2a r | `results/t854/score.json:17`, `results/t854/README.md:17` | r .01533 against .014982. The gap is +.00035, 2.1 of T854's own 999-draw standard errors (.000168). My bar was 2. |
| IT2a call | `results/t854/README.md:3`, `scripts/t854_carry.py:228` | the floor test r >= .015 fails on the exact r by .000018, so the verdict condition does not hold in IT2a |

Why: 999 draws leave a null mean uncertain by ±.00017 in r, and the filed seed drew high. T854's own 20 other
seeds ranged .0147 to .0152 (mean .01502, `results/t854/stability.json`), and .0153 sits above all of them.
T854's README already says IT2a is "a coin flip on the floor". This recount settles the coin: the expected r is
under the floor. The failure is the size of one seed's noise, not a counting error.

## Checks that pass

- **Gap parse.** Drawing gaps `<->` sit between letters with no dot in 616 ZL and 636 IT2a loci. Read as a
  word space, my runs equal T854's. Joined across them, I get 13,458 and 13,446 runs, so T854 did not join.
  Its parse (`scripts/t806_tie.py:30-37`, used at `scripts/t854_carry.py:33`) splits at every gap. No gap sits
  inside a bracket or brace.
- **Set iteration.** `sorted(set(frames))` (`scripts/t854_carry.py:92`) only numbers frames, and the score
  uses frame ids through bincount, so order cannot move r. My counts are identical under PYTHONHASHSEED 0 and 12345.
- **Placebo.** My reading of fill 10 (place of the run on page k less that of the run on the next page, 2 to 8,
  each page shuffled alone) gives T854's pair counts exactly and r within 2 standard errors.
- **Edit distance.** My DP and the library's Levenshtein agree on 20,000 random frame pairs.
- **p.** At most .005 in both readings under my shuffles.

## Limits

- p was not compared digit for digit; shuffles differ.
- Reading choices I made (`[:x]` alone is an unreadable word that keeps its place; pages grouped by folio id
  in the locus) were fixed in the plan and match T854's counts, so they cannot be told apart from its choices here.
- The control variate was added after the first pass (exploratory). It only confirms the exact mean.
- numpy was missing on this sprite. I installed it with `pip --target` into `dl/t870_pylib` and ran without
  `-I` (`PYTHONPATH` set), so the `-I` run pattern was not used.

## Files

| File | What |
|---|---|
| plan.md | rule, my fills, checks and bars, before any run |
| checks.csv | every check with its result |
| recount_ZL.json, recount_IT.json | first pass, 8,000 draws |
| recount_ZL_s1.json, recount_IT_s1.json | second pass, 6,000 draws, with the control variate |
| side_checks.json | gap loci, edit distance check |
| run_*.log | run output |
