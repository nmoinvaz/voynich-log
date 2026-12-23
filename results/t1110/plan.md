# T1110 plan: independent recount of T788's v101 d-form test

Written before any count. Sources read: `results/t788/README.md`, `results/t788/plan.md`, F881, and T442b's GC table
(`results/t442/t442b_tables.json`, key `GC`) as data. No T788 script, `t788.md`, `score.json` or `gate.json` is read
before the counts below are written to `results/t1110/`.

## Hypothesis

T788's published numbers follow from its stated rule when recomputed from scratch: 117 eligible word types, S -7.5,
r -.065, shuffle SD 10.3 (null mean 0.0), one-sided p .774, and a gate that finds a word preference of SD .5 logit in
200 of 200 runs.

## What favors it, what refutes it

Favored over "the numbers depend on code the plan does not state": an independent parse from the plan reaches the same
117 types and the same S and r to published precision, with draws agreeing within error.

Refuted by any one of: the type count differs from 117; S differs from -7.5 at one decimal; r differs from -.065 at
three decimals; the shuffle SD or p disagrees; the gate calls fewer than the tolerance below. Each failing case goes
to `checks.csv`. Undecided if a check cannot run.

## Rule (from the task, fixed here)

- Supported: 117 types exact; S and r match at published precision; shuffle SD and p match; gate 200 of 200 or within 3
  standard errors.
- Refuted: any one fails, with a concrete case. Undecided: a check cannot run.
- Draw-based values (null mean, shuffle SD, p, 95% point, gate counts) match if within 3 Monte Carlo standard errors of
  the published value. The standard error of a difference is sqrt(SE_published^2 + SE_mine^2). Published SEs: p .774
  from 10,000 draws gives .0042; shuffle SD 10.3 from 10,000 draws gives SD/sqrt(2N) = .07 plus rounding .05.
- Where computable without draws (null mean, null SD of S under independence of the halves) I compute it exactly
  and judge it exactly, at the published precision (SD to .1).
- Gate count: the pass bar is c >= 200 - 3*SE, with SE = sqrt(200 * q * (1-q)), q = 200.5/201 (a plus-half correction,
  since a 200/200 count has zero binomial SE). That is c >= 198. The bar of 160 in the plan is reported too.
- Seeds are my own: Random(1110) for draws, Random(11101) for the gate.

## Parse, from the plan text (step -> choice)

1. Loci: type letter P (second character of the locus code), any marker and subtype. Pages from `<fNNN>` headers;
   quire from `$Q=`.
2. Text: remove `<%>` and `<$>`. Each `@NNN;` code is an unreadable glyph. Any `<->` splits (none in GC2a). Braces,
   apostrophes and `[a:b]` are handled as the plan says (none occur in GC2a; reported).
3. Words: split on `.`, `,` and spaces. A word with a glyph the table maps to `?`, or one absent from the table, or an
   `@NNN;` code, is dropped as a token but keeps its slot for line position.
4. EVA word: concatenate table values. Word type is that string, so `6`, `7`, `8` all give `d`.
5. EVA glyphs for context: greedy cth ckh cph cfh ch sh, else one letter. Previous and next glyph of the `d`; word
   edges are their own context values.
6. Line position: first, middle or last word among all split words of the line; a one-word line is first.
7. Paragraph start: line begins with `<%>`.
8. Token: each `d` occurrence, label minority if v101 `7` or `6`, main if `8`. One token per (word type, line, previous
   glyph, next glyph), the last one on the line, as the plan states.
9. Stratum: page x (previous, next, position, paragraph start). Strata with one word type are dropped.
10. Halves: quires in the order A B C D E F G H I J K L M N O Q S T, alternate positions.
11. Types: 3+ kept tokens in each half. z = (O - E)/sd per type and half, with E and sd the exact hypergeometric
    moments summed over strata, finite-population term included; z = 0 where sd = 0. S = sum zA*zB. r = Pearson r of
    zA and zB over the eligible types (all 117; the 107-type value is reported as well).
12. Shuffle: labels permuted within strata. Only strata with both labels matter. 40,000 draws. p = (1+#S* >= S)/(N+1).
13. Gate (stand-in labels): per run, each word type gets a preference u ~ N(0, SD) on the logit scale; in each stratum
    the observed number of minority tokens is placed by successive draws weighted by exp(u of the token's type). This
    keeps each stratum's share exactly and lets one shuffle set serve every run. Called when one-sided p <= .05 against
    my shuffle set. Arms: word preference SD .5 and no preference (calibration, expected near 10 of 200, bar <= 20).
    Local copying and line drift are not specified at a level that can be rebuilt; not run.

## Checks against the filed counts (before scoring)

Published counts to meet: loci glyph counts 9,429 / 2,370 / 88 for `8` / `7` / `6`; 8,077 tokens; 117 types covering
5,527 tokens; minority share .229. If a count misses, the parse step is varied one at a time (step list above), each
variation labeled exploratory, and T788's code is read only then to take its convention for the unstated step. Every
such step goes in the unstated-steps table as a plan defect, not a failing check.

## Controls, run first

- Exact moments against 40,000 draws on the real strata (mean and variance of each eligible type's count, and
  Var(S)): must agree within 3 standard errors.
- Gate no-preference arm: called <= 20 of 200.
- Gate word-preference arm is the positive control and the check both.

## Amendments (dated by order of work; no score or gate run existed at the time of each)

1. After the parse stage: with glyph context taken as units (cth ckh cph cfh ch sh, step 5) the kept tokens are 7,944
   and the eligible types 114, against the filed 8,077 and 117. With context as single EVA letters (variant `single`,
   exploratory) all four filed counts reproduce (8,077; 117; 5,527; .2286). Locus glyph counts reproduce exactly
   (9,429 / 2,370 / 88) once `fRos` paragraph loci are admitted (my first page-name pattern dropped them). T788's code
   was then read: it takes previous and next glyph as single letters of the lowercased EVA word. Step 5 is replaced by
   that convention; the units reading stays in `counts_default.json` as the plan-literal arm.
2. Before any gate run: step 13 conditioned stratum totals. The plan says "planted labels keep each stratum's share on
   average", which reads as per-token Bernoulli draws. Two gate designs are run and both reported: (a) `cond`, my
   original design above; (b) `bern`, per-token Bernoulli with p = stratum share shifted by u on the logit scale
   (share clipped to [.001, .999]; strata with share 0 or 1 stay fixed), the run's own stratum moments, and fresh
   shuffles per run (1,000 draws, since a run set of 800 at 10,000 each is out of reach in the standard library; the
   call is p <= .05). The called counts are compared to 200 / 200 under the tolerance above.
3. Reading T788's code after the counts also showed these unstated steps (listed in README): `<~>` deleted not split;
   `<!...>` comments deleted; `<@H=n>` hand marks left in the text so the word that holds one is dropped; quires in
   first-appearance order; z over types with variation in both halves for S and the correlation.
