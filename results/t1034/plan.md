# T1034 · Independent recount of T852

[Issue 637](https://github.com/nmoinvaz/voynich-log/issues/637). Fixed before any check.
Python 3.10 standard library, one process, below-normal priority.

## Inputs

- GC2a-n, ZL3b-n and IT2a-n from `dl/ivtff`. Their SHA-256 must match `results/t852/sources.csv`.
- `results/t786/pages.csv`, column `ref_Q`, for the quire of every panel.
- `results/t442/t442b_tables.json`, only to compare my full table with it.

## Order of reading

Read before this plan: the #455 rule and comments, `results/t852/README.md` and `plan.md`,
the upstream T442b method (`t442b_map.py`, `t442_ivtff.py`, `t442_load.py`, `ploci` in
`t442a_survey.py`), its output files and the T786 plan. The T852 plan names T442b as its method.
README figures and `inventory.csv` (counts, sample digest) have been seen.

Not read until my first pass is pushed: `scripts/t852_*.py` and the other `results/t852` files.

## Method

1. Parse the three files with my own reader, following the T442 conventions.
2. Pairs: P loci shared by GC and a reference, keys sorted by (page name, number), same token
   count, reference token plain a-z after lowercasing, GC token with no `?` or `@` unit, and
   reference length at most 4 per unit. ZL pairs first, then IT2a.
3. Priority: Random(4420) samples 15,000 indices. The unused indices, ascending, are shuffled by
   the same generator and appended.
4. Each fold: drop pairs on the quire's panels, keep the first 15,000 of the priority list.
5. Fit: monotone EM, 0 to 4 EVA characters per unit, 10 rounds, empty weight .05 in the first,
   floor 1e-7 after. A unit maps if expected count >= 10 and the top string holds >= .5.
6. Render each tagged GC P word with the full table and its quire's table. Readable means the
   lowercase string is all a-z. All other strings are one state.

My EM may group equal pairs and weight them. The math is the same, the float rounding is not.

## Rule

Supported if 36,663 tagged words, 150 changed, 41 lost, 109 gained and 685 originally unreadable
reproduce exactly and no word readable under both tables changes spelling. Refuted if one differs
under the reviewed code's conventions, with a concrete case. Undecided if a check cannot run.
The 1% call is compared as integers: 100 * changed <= tagged.

The fit is floating point. Report the smallest margin of any unit to the count threshold, the
share threshold and a tie for the top string, over all tables.

## Checks

- Full table equals the archived GC table. 37,541 pairs. No untagged word.
- No training pair on a held-out quire. A fold that removes nothing renders nothing differently.
- After the first pass: occurrence states equal `changes.csv` and `folds/`, per-quire rows equal
  `score.csv`, unit differences equal `units.csv`, and the README tables match.
- Negative control: one altered occurrence state must fail the comparison.
- Two runs byte-identical.

## Unstated conventions

Each one taken from reviewed or upstream code goes in the unstated-steps table of the README.
Anything changed after the first pass is listed as fitted.
