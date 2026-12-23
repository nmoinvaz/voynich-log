# T1019 plan: does an independent recount reproduce T918's page-half clumping?

Written before any count. Inputs read: `results/t918/plan.md`, `results/t918/README.md`, the T1019 task rule.
Not read before the first count: any T918 script. `results/t918/*.csv` are used only as targets to compare against.

## Hypothesis

T918's Currier B figures (r .066 ZL3b over 412 types, r .013 IT2a over 424 types) follow from its stated rule when
recomputed without its code.

## Favors / refutes

- Favors: an exact match on type counts and r to 3 decimals under a reading that takes only what the plan states.
  A match only after adopting the reviewed code's conventions counts, but every convention adopted is listed as a
  plan defect.
- Strongest alternative: the numbers depend on choices the plan does not state (glyph units, response transform,
  scaling, half order), so the stated rule alone does not fix them.
- Refutes: type count or r (3 decimals) differs under the reviewed code's conventions for unstated steps.

## Method (standard library only, own code `scripts/t1019_recount.py`)

Pass 1, the plan taken literally. Every choice below is mine, made before seeing a number.

1. Lines: loci whose type begins with `P`, from ZL3b-n and IT2a-n. `<->` and `<~>` become `.`; every other `<...>` tag
   is deleted; `,` becomes `.`; `[a:b]` becomes `a`; `{` and `}` are deleted, their content kept. Split on `.`.
   Words with a character outside a-z are dropped, empty words ignored.
2. Pages: header `<fX>` with `$L=B`, with at least one P locus line. Group key = (`$I`, `$H`), missing as `None`.
   Pages keep file order. Within each group, the 1st, 3rd, 5th... page is half 1; the 2nd, 4th... half 2.
3. Types with 3 or more tokens in each half. n_h = the type's tokens in half h.
4. D_h = (sum over groups of pages in half h holding the type) / (sum over groups of the expected number of such
   pages). Expected for a group's half: N slots, page i with L_i slots, the type with n tokens in that group-half:
   sum_i (1 - C(N-L_i, n) / C(N, n)). Computed with exact integers.
5. Glyphs: `ch` and `sh` are one glyph; every other letter is one glyph.
6. Per half, weighted ridge. Response D_h. Weight w = sqrt(min(n_1, n_2)), loss sum w (y - Xb)^2 + 1 * sum_{penalized} b^2.
   Unpenalized columns: intercept, ln n_h, (ln n_h)^2, 1/n_h. Penalized, columns unscaled: glyph count of the spelling;
   one column per glyph occurring 10 or more times summed over the types in the fit (each type once); one column per
   each of the 40 commonest glyph pairs (a `^` before and a `$` after the spelling count as symbols; commonest by
   occurrences summed over types, ties by alphabetical order).
7. r = weighted Pearson correlation (weights w) of the two halves' residuals.
8. The verdict uses no Monte Carlo: only type counts and r. T918's own p values depend on its 2,000 shuffles and
   are not recomputed.

Pass 2: after pass 1 is scored and stored, read the T918 script, list each place where pass 1 differs, and rerun with
the reviewed code's convention. The convention list is written to `plan_addendum.md` with its sha256 before pass 2
is scored. The verdict is judged on pass 2; pass 1 is reported as the plan-only reading.

## Checks (checks.csv)

Against `results/t918/reader.csv`: pages, tokens, types, dropped words, gap marks, doubtful commas, groups.
Against `types.csv`: residuals of the 20 listed types. Against `results.csv`: types and r. Every failing check lists
its file:line.

## Decision rule

| verdict | rule |
|---|---|
| supported | pass 2 gives 412 and 424 types exactly and r rounds to .066 and .013 |
| refuted | one of those four fails under pass 2, with a concrete case |
| undecided | a check cannot run |

Anything added after the first count is labeled exploratory.
