# T947 plan: does an independent recount reproduce T940's slot-class null? (#550)

Frozen before any count. Script `scripts/t947_recount.py`. Written from `results/t940/plan.md` and
`results/t940/README.md` only. T940's scripts, T936's scripts and the T865 loader were not opened.
Allowed reuse: none planned; the parser is written fresh.

## Hypothesis
T940's B statistics (D_slot -.054 in ZL3b-B, -.052 in IT2a-B) follow from its stated rule when the
rule is recomputed without its code.

## What would favor it over the strongest alternative
The strongest alternative is that the published numbers depend on a step the plan leaves open
(glyph units, markup, commas, gaps, where a class cut falls, tie order). Favoring: R, type counts and
null means agree to the printed precision under a plain reading of each open step, and the D_slot
agrees to two decimals under the several readings of each open step that I try.

## What would refute it
A cell whose D_slot differs at the second decimal beyond shuffle error under the reviewed code's
reading of the open steps, or whose bin edges differ, with a concrete case.

## Rule (fixed)
Rebuild, in IT2a-n and ZL3b-n, A and B, manuscript only:
1. Cells: running text, A or B by page `$L`, labels excluded. Targets: IT2a-A 11,081, IT2a-B 22,797,
   ZL3b-A 11,194, ZL3b-B 23,002 words.
2. Glyphs: cth ckh cph cfh ch sh are single glyphs, other characters single.
3. Types: distinct spellings in the cell of 4 or more glyphs (targets: 4,470 / 4,402 / 2,926 / 2,887
   for IT2a-B / ZL3b-B / IT2a-A / ZL3b-A). R = share of types where a glyph occurs twice with at least
   one glyph between.
4. Slot class: for each glyph, mean of (index + .5) / length over scored types, each type counted once
   per glyph occurrence. Sort by mean (ties by first appearance in lexicographically sorted types).
   Cut into 5 classes of equal glyph-occurrence counts. Primary cut: a glyph takes the class holding
   the midpoint of its cumulative count (floor(5 * (cum_before + n/2) / N)). Alternatives reported:
   class by cumulative count before, class by cumulative count after.
5. Null: shuffle glyph occurrences among positions of the same class across all scored types.
   D_slot = R - null mean. Primary null mean: 4,000 shuffles (exact enough: sd of the mean
   about .0001). Also reported: the first 20 shuffles as T940 used, and p_low from 1,000 shuffles,
   p = (1 + count(D* <= D)) / 1001 with D* = R* - null mean.
6. Seeds: `Random('947:' + label)`; the draw order is mine, so the 20-shuffle mean is not T940's draw.

## Checks (per cell, in checks.csv)
| check | reproduces if |
|---|---|
| words | cell word count equals the plan's count |
| types | type count equals the README's |
| R | equals README R at 3 decimals |
| null_mean | within .0025 of README's (T940's 20-shuffle mean has error about .0013 per sd; 2 sd) |
| D_slot | same value at 2 decimals, or within .0025 of README's D |
| p_low | B: at floor (<= .005) as README |
| edges | class sizes equal to within one glyph's count and class membership identical across the three cut conventions, else reported as a plan defect; compared with T940's code after the recount |

## Verdict
* SUPPORTED if every D_slot reproduces (2 decimals, within shuffle error) and the bin edges match.
* REFUTED if one fails under the reviewed code's reading of the unstated steps, with a concrete case.
* UNDECIDED if a check cannot run.
The sensitivity to each open step (commas, gaps, `?` words, apostrophes, [a:b], {..}, fRos, circle
and ring text, cut convention) is reported. An unstated step is a plan defect, not a failing check.
The sequence: first count under my plain reading; if the cell sizes miss the plan's, read T940's
loader for its convention, list the step in the unstated-steps table, and judge numbers under it.
Anything beyond this is labeled exploratory. No decoding.

## Controls (run first, kept)
* Plant: a lexicon with every type of 4+ glyphs built iid by glyph (no class structure) gives D_slot
  about 0 at the slot null (mean over 20 copies within .003 of 0).
* Plant 2: a lexicon where each type repeats a glyph by construction gives R 1.0 and D_slot above 0.
* Hand check: a 3-type toy lexicon whose bins and R are computed by hand.
