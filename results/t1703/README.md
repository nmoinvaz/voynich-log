# T1703: recount of T1693

Issue #1307. **Verdict: supported.** T1693's **refuted** holds.

Every deciding value matches, both gates pass and the call follows. The call rests on the exact p,
.055074, which has no Monte Carlo error. Three report cells and one sentence are wrong or
misrounded; none of them decides.

## Deciding values

"Blind" was saved and pushed before any T1693 script or JSON was opened (commit `f06ec437`).
"Replayed" runs my code with T1693's stratum order and seed strings.

| Value (`IT2a` unless said) | T1693 | Blind | Replayed | Result |
|---|---|---|---|---|
| Units at distance 1 | 2,482 | 2,482 | 2,482 | match |
| Agreements, observed | 1,495 | 1,495 | 1,495 | match |
| Agreements, expected (drawn) | 1,469.8 | 1,469.96 | 1,469.80 | match |
| Excess, points of units | +1.02 | +1.009 | +1.015 | match |
| p (10,000 draws) | .0507 | .0560 | .0507 | match |
| Exact p | .0551 | .055074 | .055074 | match |
| Forecast, copies with p < .01 of 1,000 | 991 | 991 | 991 | match, gate passes |
| Positive control, of 20 | 20 | 18 | 20 | match, gate passes |
| Excess at distance 2, points | +2.41 | +2.39 | +2.41 | match |
| Excess at distance 3, points | +2.08 | +2.08 | +2.08 | match |
| `GC2a` excess, points | +1.04 | +1.041 | +1.04 | match |
| `GC2a` p | .0614 | .0605 | .0614 | match |

## p and its Monte Carlo error

| p for `IT2a` | Value | Monte Carlo SE | Distance from .05 |
|---|---|---|---|
| T1693 draw, seed 1693 | .0507 | .0022 | 0.3 SE |
| Blind draw, seed 1693, other stratum order | .0560 | .0023 | 2.6 SE |
| Exact | .055074 | none | above |

* The logged draw alone does not decide the call. It sits 0.3 SE above the bar.
* The exact p decides it. It is above .05, so **refuted** follows.
* A fresh 10,000-draw seed would give p at or below .05 with chance 1.1%.
* The same seed gives .0507 or .0560 depending on the order the strata are drawn in.

The blind positive control passed exactly at its bar, 18 of 20. At 99.1% power per copy, 18 or
fewer of 20 has a chance of about 1.4%. It is within tolerance of 20, and T1693's own streams give
20.

## Checks

`checks.csv`, one row per check, with the target as `file:line`.

| Section | What it checks | Pass | Fail |
|---|---|---|---|
| blind | report values against the blind counts, within tolerance | 32 | 0 |
| exact | counts, twin lists, and units, agreements, mean and SD of all cells | 572 | 0 |
| replay | every drawn value in the score, forecast and control JSON | 486 | 0 |
| gate | forecast, control and call | 3 | 0 |
| mutant | three wrong rules must move the exact cell | 3 | 0 |
| report | every cell of the two distance tables and three sentences | 98 | 3 |

## Failing cases

| Target | Report says | Value | Cause |
|---|---|---|---|
| `results/t1693/README.md:39`, distance 1 ch/sh p | .063 | .062494 | rounded twice; prints .062 |
| `results/t1693/README.md:52`, distance 3 Currier A pooled p | .018 | .017498 | rounded twice; prints .017 |
| `results/t1693/README.md:57`, line break cell sizes | 3 to 69 units | 3 to 84 | 69 is the largest Currier cell; the pooled cell holds 84 |

One more disagreement is between T1693's own plan and code.

* `results/t1693/plan.md:45` takes no unit from a locus where `ZL3b` or `IT2a` marks a drawing gap.
* `scripts/t1693.py:161` applies that to distances 1 to 3 only. Line break units on those loci stay.
* My blind count followed the plan. Four `GC2a` line break cells differ (pooled 87 units, not 85).
* `GC2a` is exploratory, so no verdict moves. The `exact` rows are judged under the code.

## Unstated steps

The committed loader reproduces every line, word and twin count. No older loader was needed.

| Step | Report and plan | Reviewed code, adopted | Blind choice | Effect |
|---|---|---|---|---|
| Order the strata are drawn in | not stated | pair, twin in (A, B) word order, page, third (`t1693.py:170`) | twins by token count | drawn values only |
| Seed strings for cells, copies, controls | only 1693 for the deciding p | `1693:{file}:{distance}:{language}:{pair}` and like (`t1693.py:253`, `342`, `365`) | own strings | drawn values only; control 18 or 20 |
| Bisection bracket for `c` | 20 steps | 0 to .5 (`t1693.py:313`) | 0 to 1 | none visible |
| SD behind the 95% band | not stated | exact SD (`t1693_graph.py:39`) | drawn SD | band 1.23, not 1.22 |
| z bar | 2.3263 | 2.3263478740 (`t1693.py:31`) | 2.3263 | none seen |
| Line break, second line | next locus, no paragraph end between | next kept line, next number, locator `+` (`t1693.py:166`) | next number, no `<%>` or `<$>` | none on `IT2a` |
| Line break on a drawing-gap locus | plan says no unit | kept (`t1693.py:161`) | dropped | 4 `GC2a` cells |
| A word in two twins of one pair | not stated | stop with an error (`t1693.py:116`) | take the more frequent twin | none, no such word |

## How independent

* Blind: the script and its values were pushed before any T1693, T1607, T1600 or T442 script or
  T1693 JSON was opened.
* Not blind on the loader. Notes from earlier recounts say the reviewed readers keep the letters
  inside braces, and that T1600's shuffles hold a line's first and last words.
* `plan.md` lists what was read first, with the tolerances and the deciding rows.
* The replay is not independent in its choices. It takes T1693's order and seeds, and runs my code.

## Not checked

* T1693's 40 reruns over hash seeds 0 to 4.
* The report's reading of the distance results, which it calls open.

## Commands

Python 3.10, standard library, one process at below-normal priority.

| Command | `PYTHONHASHSEED` | Exit |
|---|---|---|
| `py -3.10 -B -s scripts/t1703_recount.py <dl> results/t442/t442b_tables.json <out>` | 0, 4 | 0, 0 |
| `py -3.10 -B -s scripts/t1703_compare.py <dl> results/t442/t442b_tables.json <out>` | 0, 4 | 0, 0 |

Each pair of outputs is byte-identical (`recount.json`, `checks.csv`). No value depends on set or
dict order between the two seeds.
