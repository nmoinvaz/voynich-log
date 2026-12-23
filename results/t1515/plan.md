# T1515 plan: recount of T214

Written before any count. Sources read: issue #1118, results/t214.md, T214's row in tasks.csv, F212 in findings.csv, and the module docstring of the reviewed script (title and usage lines only). No reviewed code, loader or other output has been read.

## Counted

For ZL3b-n and IT2a-n separately: maximal chol runs and their neighbors, pairs of runs on different lines, top neighbors, cthaiin beside chol (Currier A and all text), ABAB sites, exact triples, the lines holding three or more chol in a row, and the same-leaf chance. No value uses random draws.

## Parse, blind pass

1. Files: ivtff/ZL3b-n.txt and ivtff/IT2a-n.txt under the data folder. Every locus of every type.
2. Per locus: drop `<!...>` comments, `<%>` and `<$>`; any other `<...>` tag breaks words. `[a:b]` takes `a`. `{...}` keeps its letters. `@NNN;` becomes `?`.
3. Words split on `.`, `,` and spaces. Every non-empty piece is a word.
4. chol run: maximal consecutive words equal to `chol` within one locus. Neighbors: the word before and after it in that locus.
5. Pairs: unordered pairs of runs in different loci. Any share: the neighbor sets intersect. Opposite sides: left of one equals right of the other.
6. Neighbor slots: existing left and right neighbors of the runs. Top eight by count; share = count / slots.
7. cthaiin beside chol: cthaiin tokens next to a chol. chol-neighbor slots: for each chol token, its existing previous and next positions (the report gives 732 here against 684 above, so the two differ). Expected = cthaiin tokens x slots / words. p = Poisson P(X >= observed).
8. Currier A: pages with `$L=A`.
9. ABAB site: four consecutive words x y x y, x != y, within a locus; each window counts.
10. Exact triple: maximal run of three or more identical words. Pairs of triple sites of one word share a neighbor as in step 5.
11. Leaf: the folio number; pages without one are skipped. Chance that some leaf has both, with a ABAB leaves and b triple leaves placed at random among N leaves with text: 1 - C(N-a, b) / C(N, b).

## Tolerances

Every value is exact: a count or list must be equal, and a rounded value must equal the report at its last printed digit. No p or chance is drawn here. If the reviewed code turns out to draw one, it matches within 4 standard errors of the difference, sqrt(SE_target^2 + SE_own^2), plus half the last printed digit, at the draw count the code ran; at 0, 1 or the floor each SE comes from pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).

## Deciding rows

All ZL values printed in results/t214.md and F212, and F212's IT claim (chol chol chol only at f8v.8 and f47r.7, each with cthaiin beside it on opposite sides). Other IT values have no target and are not deciding. The call follows if the any-share is not below 1%, the bar of T214's rule. The opposite-side share is reported against the same bar.

## Decision

Supported if every deciding value matches and the call follows. Refuted if one fails, with a concrete case. Undecided if a check cannot run. Where T214's row leaves a step unstated, the final judgment uses the reviewed code's convention, read only after the blind pass is pushed. If the logged values need the loader as it ran when logged, that loader judges and the committed loader's values are reported beside them.
