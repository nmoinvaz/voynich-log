# T868 · Does an independent recount reproduce T863's first-word o in labels?

Review of T863 (results/t863/plan.md, README.md). Written before any check.

## Hypothesis

T863's counts and tails follow from its stated rule when recomputed without its code.

## Rule, as I read it from T863's plan and README

Data: `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt` (same md5 as the archive's `voynich_20261028/data`).

Unit: an L locus line `<page.num,[marker]L..>` with marker in `@ + = * & ~` or none (T409's locator rule;
`/L0` and `!Lf` loci are outside it). Key = (page, locus number). A key is unique if one admitted line has it.

Cleaning (T409): drop `<!...>` comments, keep the first alternative of `[a:b]`, read `<->` as a word break,
drop braces and any other `<...>` tag, split on `.` and `,`. Pieces are the nonempty results.
A comma anywhere in the cleaned text marks the locus as comma-bearing.

Keep a locus if: unique, at least two pieces, every piece is `[a-z]+` and has at least two glyphs
(glyph = cth, ckh, cph, cfh, ch, sh, else one letter). Otherwise drop the whole locus. No later word is
promoted. Mixed = kept locus with 0 < k < n, k = words beginning with o.

Statistic: X = loci whose first word begins with o. Under uniform order within each locus, each locus
contributes Bernoulli(k/n). Exact upper tail P(X >= observed) by convolution, with exact fractions.

## Checks (each compared with results/t863 to 3 significant figures)

| # | Check | Reference |
|---|---|---|
| 1 | Eligible-word totals 1,072 and 945; keys 1,028 and 882; duplicate, under two, invalid, kept, mixed | coverage.csv, README |
| 2 | X, n, first share, later o, later slots, later share, expected X, p, all three arms per reading | score.csv, README |
| 3 | Per-locus n and k, locus by locus | margins.csv |
| 4 | Comma-free arm and shared identical-sequence arm, incl. identical row in both readings | score.csv |
| 5 | Gate cut and exact call probability for odds 1 and 4 | gate.csv |
| 6 | Code read of scripts/t863_*.py: set iteration, promoted later word, ordering | file:line |
| 7 | Drawing-gap marks `<->`, `<~>`: parse must not join words across them | any L locus affected |

## Controls, run before scoring

* C1: my tail function against exhaustive permutation of a toy with constant and mixed loci.
* C2: my tail function against an independent integer-weight polynomial, and a Monte Carlo check on real margins.
* C3: a deliberate mutation that promotes a later word after a failed first word must change the kept count
  on a fixture and on real data. If the real kept count does not move, the mutation test is vacuous.
* C4: results stable under hash seeds 0 and 1 (set iteration).

If a control fails, report that and do not score.

## Decision

* supported: every check 1-5 matches to 3 significant figures (counts exactly) and the code read finds no
  set-order dependence or promoted word in the scored path, and no L locus is joined across a gap mark.
* refuted: any check fails with a concrete case (file:line).
* undecided: a check cannot run.

Anything beyond this list (extra sensitivity on whitespace, glyph rule) is exploratory and labeled so.
