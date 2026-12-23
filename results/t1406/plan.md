# T1406 plan: recount of T183

Sources before the counts: issue #1009, the T183 section of results/t177_183.md, T183's tasks.csv
row and F185. Written before any count.

## Counts

Data: ZL3b (`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`).

1. Pages: page headers with `$I=H` and `$L=A`, in file order (taken as folio order).
2. Words: every locus line of the page, all locus types. Drop `<!...>` comments. `<->` and `<~>`
   split words; other `<...>` tags are removed. `[a:b]` takes the first reading. Braces are removed
   and their letters kept. `.` and `,` split words. A word is kept if it is all a-z after these steps
   (so words with `?` or `@nnn;` are dropped).
3. Keep pages with 80 words or more.
4. JS of every pair's word relative frequencies (base 2).
5. Folio distance: absolute difference of folio numbers (recto and verso of a leaf: 0).
6. Spearman rho over all pairs, average ranks for ties.
7. Permutations: 200 shuffles of which page sits at which folio position (seed 1406), recomputing
   rho. p = (1 + draws with rho >= observed) / 201, one-sided.

## Rows and tolerances

| Row | T183 | Tolerance | Deciding |
|---|---:|---|---|
| Voynich pages | 51 | exact | yes |
| Voynich rho | +.198 | equal at 3 decimals | yes |
| Voynich p | .005 | see below | yes |
| Call: rho > .1 and p < .01 (drift) | yes | same call | yes |

Latin and Naibbe rows are out of scope and taken as printed.

p: within 4 standard errors of the difference plus .0005. If the p is above the floor in both runs,
SE_own = sqrt(p_own (1 - p_own) / n_own) and SE_target = SE_own sqrt(n_own / n_target). If either
sits at 0, 1 or the floor, each SE is sqrt(pbar (1 - pbar) / n) with
pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2). n_target is the draw count T183's code
ran once read, 200 until then. With 0 hits in both at 200 draws the tolerance is .0204.

## Decision

- supported: every deciding row passes and the call follows.
- refuted: a deciding row fails under the reading judged, with the concrete case.
- undecided: a check cannot run.

Unstated steps are first read as above. After the blind counts are committed, T183's code is read;
rows are then judged under its convention, listed in unstated.csv. If the logged values need the
loader that deleted the letters inside `{...}`, they are judged under it and the committed loader's
values are reported beside them.
