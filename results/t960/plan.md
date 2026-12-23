# T960 · Does an independent recount reproduce T941's bench gallows readings?

Review of T941 (F1031). Written before any check. Inputs: results/t941/plan.md
and README.md, and the data in dl/ivtff. T941's scripts are not read until the
blind recount (stage 1) is written to disk; they are never imported or edited.

## Hypothesis

T941's counts follow from its stated rule when recomputed without its code:
8 of 1,125 bench sites and 56 of 8,917 plain sites read differently by ZL3b and
IT2a; expected bench 8.08; upper p .580; power .91 at threefold odds.

## Rule (fixed before running)

Rebuild from T941's plan the shared equal-count P lines, slot-paired
single-gallows words, bench and plain sites, X, the strata (page, initial
position), the exact hypergeometric convolution null and the power at threefold
odds. Supported if every count reproduces exactly and E, p and power to 3
decimals. Refuted if one fails, with a concrete case (file:line). Undecided if a
check cannot run.

Checked values (all from T941's README and the hypothesis):

- coverage: 4,024 line keys, 1 without unique pair, 1,145 unequal, 2,878 equal,
  23,499 positions, 10,042 eligible
- pooled, A, B: bench mismatches/sites, plain mismatches/sites, E, upper p
- 390 strata and the margins hash a7ee4134...6672
- critical count 13, exact size (.0398), power (.9135)
- Monte Carlo calls (12 of 200 null, 187 of 200 plant): secondary. They depend
  on draws and on an unstated integer scaling of the weights. A miss there is
  reported as a plan defect, not scored as a failed count.

## Unstated steps

Where T941's plan is silent I fix a blind convention below, run stage 1, then
read T941's code (stage 2), adopt its convention where it differs, and list
every such step in the unstated-steps table. The verdict is judged under the
reviewed code's conventions. An unstated step is a plan defect, not a failing
check. Blind conventions:

1. Locus: `<page.N,xPc>` with N all digits and x in `@+*=`; any P class
   (P0, Pt). Page is the text before the dot. Key is (page, N). Unique on a
   side means one such line in that file.
2. Language: `$L` of the ZL3b page header, A or B only. Others dropped.
3. Reader: delete every `<...>` block; `[a:b]` becomes a; `{x}` becomes x; split
   on `.`, `,`; `<->` and `<~>` split too (before deletion). Empty pieces
   dropped. Apostrophes, `@NNN;` and `?` stay in the token and fail `[a-z]+`.
4. Glyph units: cth ckh cph cfh, then ch and sh, then single characters,
   scanned left to right, longest first.
5. Initial: the gallows glyph is the first glyph of the word.
6. Prefix and suffix compare as glyph lists.
7. Margin hash: repr of the sorted list of ((page, int(initial)), bench, plain,
   total), page a str, over strata with at least one eligible site.
8. Null: within a stratum, X is hypergeometric (sites, bench sites, total
   mismatches). Strata independent. Exact convolution in integers. Plant: weight
   P(X=x) by 3^x, renormalize. Critical count: least c with P(X>=c) <= .05.
9. Monte Carlo: one random.Random(941); integer weights by scaling the exact
   Fractions to a common denominator; draw randrange(total); bisect on
   ascending cumulative weights; 200 null draws then 200 plant draws.

## What would favor it over the alternative

The alternative is that T941's counts are an artifact of one parse convention.
Favored if the blind convention and the reviewed convention both reproduce the
numbers, or if they differ and the reviewed one reproduces exactly. If the
reviewed convention is the only route to the numbers, the plan's gap is
reported.

## What would refute it

Any headline count, E, p or power outside the stated precision under the
reviewed convention. Report the first failing stratum or line.

## Controls (run first, kept whatever the outcome)

- Self-comparison of each file gives zero mismatches.
- Exchanging A and B readers leaves pooled margins unchanged.
- Brute-force enumeration of the null on a small stratum set agrees with the
  convolution.
- Hypergeometric mass sums to 1; E from the convolution equals the sum of means.
- Two runs byte-identical.

Labels: anything chosen after seeing results is exploratory.
