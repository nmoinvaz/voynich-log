# T1046 · Does an independent recount reproduce T832's P-line ID pairing?

Written before any count. Reviewed claim: F925 / T832 (supported). Inputs read for this plan: T832's
README and plan, T653's plan and tables, T442's survey and sources, and the data files. T832's, T653's
and T442's code is not read until the recount below has run once.

## Hypothesis

T832's counts follow from its stated rule, recomputed without its code.

| Quantity | IT2a | GC2a |
|---|---:|---:|
| Union IDs | 4,024 | 4,024 |
| Missing | 1 | 0 |
| Duplicate | 0 | 0 |
| Short | 164 | 166 |
| Eligible | 3,859 | 3,858 |
| Own number is the unique nearest line | 3,859 | 3,858 |
| Flags and reciprocal swaps | 0 | 0 |

## What favors it, what refutes it

* Favors: every row above reproduces exactly under the reading below. A near miss, such as an eligible
  count off by one, is a miss.
* Refutes: one row differs under that reading. The report names a concrete ID as file:line.
* Undecided: a check cannot run, or an input the plan names cannot be rebuilt from the data and the
  published result files.
* The strongest alternative is that the counts depend on a parse choice the plan leaves open. Each such
  choice is run both ways, and the table below says which rows move.

## Independent reading of the rule (fixed now)

1. Inventory. ZL3b-n locus lines whose type is `P*` on pages whose header has `$L=A` or `$L=B`. Header
   lines are `<fNNN>` with no comma. Page fRos is left out, as T653's 4,024 (1,557 A, 2,467 B) shows.
   Union IDs are these ZL IDs (page, number). Other readings are looked up by the same ID among their `P*`
   loci, whatever their own `$L` or paragraph flags.
2. Text. Drop the locus tag, `<...>` tags, and the separators `.` and `,`. `[a:b]` keeps the first
   alternative. `{...}` keeps its content. An apostrophe is a nonletter literal. `@NNN;` is one literal.
   GC2a: each unit goes through the pooled table in `results/t442/t442b_tables.json`; a unit the table
   lacks becomes `?`. Letter runs split into glyphs cth, ckh, cph, cfh, ch, sh, else single letters. Every
   other character is one literal, and each `?` is a literal.
3. Missing: no `P*` locus with that ID in the other reading. Duplicate: more than one. Short: unique in
   both but under 15 units in either. Eligible: unique in both and at least 15 units in both.
4. Per page, over eligible IDs only, D(i,j) = unit-cost Levenshtein(ZL i, other j) / longer unit length,
   as exact fractions. Nearest line of ZL i: the strict minimum of row i. Matched: the minimum is unique
   and sits at j = i. Swap: the nearest of i is j != i, and the nearest of j in its column is i.
   Flag: per T832's plan (unique reciprocal best number of a different ID, distance <= .10, both
   margins >= .15, nominal distance >= .30, at least 2 candidates per side).
5. Eligible IDs on one-candidate pages count in the denominator.

## Controls first (output kept even if one fails)

* Levenshtein on known pairs against a hand table, and against a second routine (full matrix) on 200
  generated pairs.
* ZL against itself: every eligible ID matches itself or, where a page holds identical texts, is reported
  as a tie. A tie is not a miss under the rule but is counted separately.
* A toy page with a planted swap, a missing line, a short line and a duplicate. The recount must find
  the swap and classify the rest.
* A deliberate mutation (swap two other-reading IDs on a page) must reduce the matched count.
If a control fails, no verdict is scored.

## Unstated steps

After the first run, T832's and T442's code is read. Every choice above that differs from the code's
is listed in README.md with its effect. The numbers are judged under the code's convention for each
such step, as the task asks. The verdict is for that reading. The independent default is shown beside it.

## Outputs

`checks.csv` (every row above, plus each failing case as file:line), `README.md`, run logs. Two runs
are compared byte for byte.
