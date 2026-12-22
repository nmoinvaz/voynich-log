# T877 plan: independent recount of T865

Issue #480. Frozen before any check ran. Script `scripts/t877_recount.py`, seed `Random(f"877:{label}")`.

## Sources

The recount follows `results/t865/plan.md` and `README.md`, and the issue text. `scripts/t865_alternation.py` is not opened until the recount's numbers are written. It is never imported or edited. The stored CSVs are read only as the values to compare against.

The stretch set is T848's (`results/t848/plan.md`, which leaves out the verse markup). `scripts/t848_brevity.py` was read for it before this plan. The recount parses the Bible XML with its own code.

## Reading

ZL3b-n and IT2a-n from `dl/ivtff`. Loci whose type starts with `P`, page language from the header `$L=`. `<->` and `<~>` become word spaces first. Then `[a:b]` takes the first branch, other `<...>` marks are deleted, `{x}` keeps x, commas and dots separate words. Tokens that are not `[a-z]+` are dropped, and their neighbors become adjacent. `ch` and `sh` count as one glyph; delta uses no glyph length.

Cells: ZL3b and IT2a by Currier A and B. A page is a folio id, a line is a locus.

## Statistic

z is the mid-rank of the token's type count over all tokens of the cell, minus its mean. Type counts are over the whole cell. rho = (sum over adjacent in-line pairs of z_i z_(i+1)) / (pairs x mean z^2).

delta = rho minus the mean of rho over 20,000 within-page shuffles (tokens move among their page's slots, line lengths kept). The exact null mean is printed beside it.

Bible stretches: Finnish, German, Latin, English (Finnish and German hold every stretch T865 did not call supported; Latin uses j to i and v to u). A size, 11,200 words from fractions .05, .25, .45, .65, .85. Words are runs of letters, lowercased. Verses are lines, pseudo-pages are 400 consecutive words, and a verse is cut at a pseudo-page boundary. 20,000 shuffles.

Bible median: the hypothesis names it, so all 190 stretches (19 languages, 5 stretches, A and B size) are also recomputed, with 2,000 shuffles.

## Checks

| check | cases | pass |
|---|---:|---|
| tokens | 4 cells | equal to `scores.csv` |
| pairs | 4 cells | equal to `scores.csv` |
| delta | 4 cells | abs difference from `scores.csv` <= .0005 |
| bible delta | 20 stretches | abs difference from `controls_stretches.csv` <= .0005 |
| bible median | 1 | median of 190 recomputed deltas within .0005 of -.1555 |
| set iteration | T865 script | no output or random stream depends on the order of a set |
| gap parse | T865 script | `<->` and `<~>` become spaces before other marks are deleted |
| shuffle unit | T865 script | the null moves tokens only within a page and keeps line slots |
| rerun | recount CSVs | byte-identical with and without `python -I`, random hash seed |

The delta tolerance is a difference, not equal rounding: the stored IT2a-A value .0365 sits on a rounding edge.

## Verdict

supported if every check passes; refuted if any comparison or code check fails with a concrete case; undecided if a check cannot run. A failed rerun check of the recount itself counts as undecided.

## Beside, no verdict

- Pages, lines, types, gap marks and dropped tokens against `reader.csv`.
- delta with ordinary Spearman over the pairs (mid-ranks taken inside the first-word and second-word columns).
- p_pos and p_neg from the first 10,000 shuffles.

No decoding is attempted.
