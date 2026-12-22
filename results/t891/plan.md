# T891 plan

Written before any recount. Sources read so far: results/t881/plan.md, README.md, and the key names of
results/t881/score.json (targets). No T881 or t806 script has been read.

## Hypothesis

T881's pair counts (ZL 1,887, IT2a 1,789), adjacencies (6,091; 5,705), S (.057; .048), S over its null
(.013; .011) and the placebo row follow from its stated rule, recomputed without its code.

## What favors it, what refutes it

- Favors: every check below inside its tolerance, with a parse chosen from the plan's text and the
  IVTFF convention alone.
- Refutes: a check outside tolerance whose cause I can trace to a concrete line or pair, after
  trying the other readings of the spec listed below.
- Undecided: a check I cannot run, or one that differs only under a reading the plan leaves open.
- Strongest alternative: the numbers come from a different parse (comma, bracket, glyph unit) than
  the plan states. The variants below test that.

## Rule as I read it

- Pages: header `$L=A` or `$L=B`. Lines: loci whose type starts with `P` (`@P0 +P0 =P0 *P0 +Pb ...`).
- Word spaces: `.`, `<->`, `<~>`, and `,` (IVTFF uncertain space). Other `<...>` tags removed.
- ZL markup: `[a:b]` takes `a` (nesting resolved inside out); `{xy}` keeps its letters; `'` dropped;
  `@NNN;` is one glyph; `?` anywhere makes the word unreadable.
- Glyph: one EVA character (`daiin` is five). Variant G2: `ch sh` read as one glyph.
- Per line: split into words, drop first and last word. Remaining words are slots, numbered 0.. in
  the line. Unreadable slots pair with nothing and are not exchanged.
- Touching: slots i and i+1 of one line, both readable.
- J[lang, last glyph of left, first glyph of right] = (obs + .5) / (exp + .5). obs = touching pairs
  with that edge pair, exp = (touching pairs whose left word ends in a) * (touching pairs whose right
  word begins with b) / (touching pairs) in that language.
- Pair {u, v}, u != v, in one language: n = touching count either order, n >= 2, k = count with u
  first. p = J(last u, first v) / (J(last u, first v) + J(last v, first u)).
  T = sum[(k - np)^2 - np(1 - p)]. S = T / sum[n(n - 1)/4]. "All" sums T and the denominator over A
  and B pairs, each with its own J. u is the lexically smaller word (the statistic is symmetric).
- Null: per page, words of readable slots permuted within cells (page, first glyph, last glyph).
  1,999 draws (more than the 999 asked), p = (1 + #{T_draw >= T_real}) / (1 + draws). Reported as
  p at 999 draws too (first 999 draws).
- Null mean of S: mean over draws. It cannot be exact: the n >= 2 filter makes T non-linear in the
  adjacency counts. Monte Carlo error is reported.
- Placebo: for each touching slot pair (c, c+1) on line j of a page with L P-lines, the right word is
  slot c+1 of line (j + L//2) mod L. Dropped if that line has no slot c+1 or it is unreadable. J from
  these placebo pairs. Null: same cell exchange, placebo pairs re-read from the exchanged slots.
  Slot numbering is over the interior slots (after dropping first and last). Variant P2: numbering
  over the whole line.

## Checks (tolerance)

| id | check | tolerance |
|---|---|---|
| c1 | interior words | exact (side number, T881 reports it) |
| c2 | pairs, A+B | exact |
| c3 | adjacencies | exact |
| c4 | S | equal at 3 decimals |
| c5 | S null mean | equal at 3 decimals (Monte Carlo, +-.001 allowed) |
| c6 | S minus null | equal at 3 decimals (+-.001) |
| c7 | adjacent p | .001 |
| c8 | placebo pairs, adjacencies | exact |
| c9 | placebo S, S null, p | S and null at 3 decimals (+-.001), p within .05 |
| c10 | exchange invariants: slot page, first and last glyph kept; J unchanged | exact |
| c11 | Currier A and B rows | pairs, adjacencies exact; S at 3 decimals |
| c12 | set iteration: S from sorted vs shuffled pair iteration | equal to 1e-9 |

Primary parse is the one above. Variants (comma as join, G2 glyphs, P2 numbering) are run only if a
primary check fails, and are labeled exploratory.

## After the recount

Read scripts/t881_order.py (set iteration, edge table) and scripts/t806_tie.py (parse), then log each
difference with file:line. Draws use Random('891:...'); any seed gives the same result inside the
tolerances.
