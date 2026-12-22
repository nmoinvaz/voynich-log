# T908 plan

Written before any check ran. Independent recount of T896 from `results/t896/plan.md` and
`README.md` only. T896's script is not read until the recount is done.

## Hypothesis

T896's six primary rows (ZL3b and IT2a, closers r, l, n) follow from its stated rule: pair counts
exactly, d and SE to 2 decimals.

## Favors / refutes

- Favors: every decisive number reproduces. Decisive means, for the six primary rows, `pairs_m`,
  `pairs_x`, `strata`, `d`, `SE`. The README's d + 1.96 SE and the verdict (refuted) follow from them.
- Refutes: a decisive number fails under the reviewed code's convention for each unstated step, with
  a concrete case at file:line.
- Undecided: a check cannot run.
- The strongest alternative is that T896's code differs from its plan in a way that moves d or SE. A
  recount that matches cannot exclude a shared misreading of the plan, so the comparison also lists
  every step the plan leaves open.

## Reading of the rule (mine, from the plan)

1. Lines: loci whose type letter is P (P0, Pb, Pc, Pr, Pt). Drop any line holding `<%>`. Drop lines
   of one word. Page = the `<fNNN>` header. Language = `$L` of the page header; pages without one
   form a group of their own.
2. Words: delete `<...>` tags except `<->`, `<~>`; split at `.`, `,`, `<->`, `<~>`. `[a:b]` -> `a`.
   Braces removed. `@NNN;` is one unit. `?` is a unit.
3. Units: first pass uses my own reading (see below); step 5 of the process replaces it with the
   reviewed code's convention and lists each difference.
4. Pair (i, i+1) in a line, gap between them is space, comma, or drawing. Drawing pairs are in no
   arm. m arm: word i ends in unit m and i+1 exists. Same for r, l, n.
5. Per language: starts = first unit of word 0; mids = first unit of words 1..n-2 not following a
   mid-line m word (any gap). Weight and score as in the plan.
6. Strata (page, next word is last). d_x, SE as in the plan with ddof 0 variance. Only strata with
   at least one m pair and one x pair count.
7. p values are Monte Carlo in T896. Mine: exact null mean and SE give a normal z as a cross check;
   a vectorized draw of the strata labels gives p. p is not decisive.

## First-pass unit reading (stated before running)

Units are single EVA letters, except `@NNN;` codes (one unit each). Apostrophe stays attached to the
letter before it. Second pass uses the reviewed code's reading and the table lists the difference.

## Process

1. Controls on my code first: a synthetic set where the m-arm score is shifted by a known amount
   (d should come out near the shift), and a label-shuffled run (d near 0). Output kept.
2. Recount, write `checks.csv`.
3. Read `scripts/t896_restart.py`. List unstated steps. Rerun under its conventions. Judge the
   numbers under that reading.
4. Any choice made after seeing results is labeled exploratory.

## Decision rule

supported if all decisive numbers reproduce under the reviewed code's convention for unstated steps
(d and SE to 2 decimals, counts exact). refuted if one fails with a concrete case. undecided if a
check cannot run.
