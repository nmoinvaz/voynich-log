# T1411 plan: recount of T090 and T091

Sources read before counting: issue #1014, results/t090.md, results/t091.md, the T090 and T091 rows
of tasks.csv, findings F087 and F088. No reviewed script or other output of either task.

## Parse (ZL3b, dl/ivtff/ZL3b-n.txt, sha256 bf5b6d4a...beccafc)

1. Page language from `$L=` in the page header (A or B). Lines are loci whose type starts with P.
2. Drop `<!...>` comments; `<->` and `<~>` separate words; drop other `<...>`.
3. `[a:b...]` takes the first reading. `{xyz}` keeps its letters (committed loader). A second
   loader deletes `{...}` with its letters (the pre-T796 loader the issue names). Both are run.
4. Split on `.` `,` and space. Keep only tokens of a-z letters (`?`, `@ddd;`, `'` words drop).
5. Line-final word: last kept word of a line. Mid-line words: all earlier kept words.

## T090 (per language A and B)

- Line-final tokens ending in m. Stem: drop the m, then strip trailing a and i letters.
- A token has an -in form if stem + aiiin, aiin, ain, iin or in is a mid-line word of the same
  language. The task row lists four endings; the report's examples also show aiiin, so five.
  The four-ending count is reported beside it.
- Share is by token. Baseline: the same test on mid-line tokens ending in l or r (drop that letter).
- Difference: unrounded share minus unrounded baseline, in points.
- Examples: line-final -m words with an -in form, by token count, with their attested forms.
- Call: short-form-like if share >= 60% and difference >= 15, else refuted.

## T091 (B pages)

- Pages of language B with 10 or more paragraph lines holding a word.
- Per page: share of lines whose final word ends in m; share whose final word ends in "in";
  mean words per line.
- Spearman with average ranks for the three pairs; partial correlation of the -m and -in ranks
  given words per line.
- Permutation: shuffle the -m shares across pages, 2,000 draws, seed 1411.
  p = (count of permuted partial <= observed + 1) / (draws + 1).
- Call: trade-off if partial rho <= -0.3 and p < 0.05, else refuted.

## Tolerances

- Counts, shares, differences and correlations match to their last printed digit.
- Permutation p: |p_target - p_own| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed
  digit; SE = sqrt(p(1-p)/n), SE_target = SE_own sqrt(n_own/n_target). n_target is 2,000 as F088
  states, replaced by the count the code ran once read. At 0, 1 or the floor the pooled SE applies,
  as the issue states. With p near .85 and 2,000 draws each this is about .045 + half a digit.

## Deciding rows

- T090, A and B: line-final -m tokens, share, baseline tokens, baseline share, difference, call.
- T091: page count, three Spearmans, partial rho, p, call.
- Example lists are diagnostic.

## Decision

supported if every deciding value matches and both calls follow; refuted if one fails under the
reviewed code's convention, with the case named; undecided if a check cannot run. If logged values
reproduce only with the brace-deleting loader, that loader judges and both are reported.
