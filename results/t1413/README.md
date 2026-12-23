# T1413: independent recount of T051 (#1016)

**Verdict: supported.** Under the loader T051's code runs (letters inside `{...}` deleted), all five section word counts, all ten pair distances to four decimals, their order and the maximum .0171 match the printed table, and the three calls follow. The Bible book distances were not recomputed and are taken as printed.

Commit and files: `scripts/t1413_recount.py DL OUT` (~22 s), `scripts/t1413_compare.py DL OUT` (~5.5 min), outputs in this folder. DL is `../../voynich-log/dl`. Python 3.10.0, standard library for the recount; numpy 2.0.1 only for the replay of the reviewed code. Two full runs (recount and compare) are byte-identical (`diff -r`). Solver commit 73d38a1c, not used.

## Acceptance

| Criterion | Result |
|---|---|
| plan.md committed before any check | 5e3cc27f, before every count |
| 5 section counts, exact | 5 of 5: 4,094 / 2,808 / 6,796 / 3,161 / 10,836 |
| 10 pair distances at 4 decimals, from unrounded values | 10 of 10; closest to a rounding tie is 5e-6 away, no tie flagged |
| order of the ten pairs, max | same order; max .0171 (Bathing B / Pharma A, unrounded .017127) |
| calls | Herbal A, Herbal B, Pharma A, Stars B pairwise .0017 to .0051 and the two smallest (.0017, .0023) are below the Bible minimum .0025; Bathing B .0124 to .0171 from all of them; max .0171 > .0025, so not more uniform |
| checks.csv with failing cases as file:line | no failing row |
| two runs byte-identical | yes |

Unrounded distances (`recount.json`): Herbal A/Stars B .001715, Herbal A/Pharma A .002291, Pharma A/Stars B .002590, Herbal B/Stars B .003111, Herbal A/Herbal B .003540, Herbal B/Pharma A .005134, Herbal B/Bathing B .012445, Bathing B/Stars B .014931, Herbal A/Bathing B .015459, Bathing B/Pharma A .017127.

## How independent

- Blind (committed before reading any code, `first_pass/`): the five counts. A matrix of 32 reader readings found one that gives all five exactly. The Herbal A and B folio bounds (f1 to f25 in A, f26 to f57 in B) were fitted to the counts.
- Not blind: the distance. The report and task row only say "spectral distance"; my three guesses (D1 to D3, `first_pass/blind_distance.txt`) gave .005 to .27 and the wrong order. The definition below was then taken from `t051_uniformity.py` and `t044_ab_spectra.py` and implemented again in stdlib (own Jacobi eigenvalue solver). It is a reproduction of the reviewed definition, not an independent derivation of it.
- Replay: the reviewed `spectrum`, `dist` and `voynich_lines` run unchanged under numpy on the same file give counts equal and distances within 2.7e-16 of mine (`reviewed_replay.csv`).

## Unstated steps

Taken from the reviewed code. "Effect" is measured by switching only that step (`toggles.csv`); a step marked "decides" changes the printed values.

| Step | Convention | Effect if changed |
|---|---|---|
| Loader | letters inside `{...}` deleted (also what the committed `chant_match.voynich_lines` does); T796 keep-letters reader gives counts 0 of 5 | decides (counts) |
| Word filter | words fully a-z only; P loci only; `[a:b]` takes a; `<->` and `,` split; `<~>` and other tags join; `<!...>` comments dropped | decides (counts) |
| Section bounds | by folio number: Herbal A f1 to f25 (A), Herbal B f26 to f57 (B), Bathing f75 to f84, Pharma f87 to f102 (A), Stars f103 up; Bathing and Stars take any language in code, language B gives the same numbers | counts decide; a bound of f24 for Herbal A fails the count (negative control), distances unchanged |
| Sample | first 2,500 words of each section, no draws | decides: last 2,500 or the whole section move every distance (max change .0050 for the last words, .038 for the whole section) |
| Network | top 100 words by count; context = top 1,000 words; window +-3 words | decides: +-2, +-4, 500 or 2,000 context words, 99 top words all move all ten distances |
| Weights | positive pointwise mutual information, each row scaled to unit length | not toggled |
| Spectrum | eigenvalues of P P^T, sorted descending, divided by their sum | decides: without the division the values change by 1.7 |
| Distance | Euclidean norm of the spectrum difference | not toggled |
| Ties at rank 100 and 1,000 | first appearance wins (`Counter.most_common`) | decides: alphabetical ties move all ten distances by up to .00075 |
| `<~>` | joins (tag removal) | splitting changes 1 count and 2 distances (max .00006) |

The distances depend only on the first 2,500 words, so the Herbal A, Herbal B bounds matter for the printed counts and the "at least 2,500 words" test, not for the distances unless the first 2,500 words change.

## Notes

- The reproduction is exact only with first-appearance tie order. It is a hidden convention of the reviewed code; a reader who breaks ties alphabetically gets distances that differ in the third decimal.
- Not recomputed: the Latin, Italian and Vietnamese Bible rows, taken as printed.
- Nothing disagrees with the T051 text or F046.
