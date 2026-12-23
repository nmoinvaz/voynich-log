# T1406: recount of T183, herbal A vocabulary drift

## Verdict: supported

| Value | T183 | Recount | Tolerance | Pass |
|---|---:|---:|---|---|
| Voynich pages | 51 | 51 | exact | yes |
| Spearman rho | +.198 | +.198 (.198323) | exact | yes |
| p, 200 permutations | .005 | .005 (0 hits) | .0204 | yes |
| Call: rho > .1 and p < .01 | drift | drift | same call | yes |

This holds under the reviewed code's convention for the unstated steps (`unstated.csv`). The Latin
and Naibbe controls were not recounted.

No deciding check fails.

## What the number depends on

- **Ties are not averaged.** `scripts/t177_183.py:125-128` gives tied values consecutive ranks in
  pair order. 1,275 pairs share only 50 page distances. With average ranks, the usual Spearman rho,
  the value is +.190, so +.198 itself would not reproduce. 200 random tie orders give +.187 to
  +.192 (exploratory): the pair order the code used adds about .008. The call does not change.
- **"Folio distance" is a page gap.** The code takes the difference of positions among the 51 kept
  pages (`scripts/t177_183.py:138`), not of folio numbers. With folio numbers rho is +.365.
- **Loader.** F185 comes after F152 in the ledger, so T183 ran with brace letters kept. That reading
  gives +.198. Deleting them gives +.204.

The blind first pass (`blind.csv`: folio numbers, average ranks, every locus) gave rho +.364 and
p .005. It reached the same call but not the value.

## Runs

ZL3b sha256 `bf5b6d4a...ccafc`, the same file the reviewed code reads. Python 3.14, standard
library, one process.

```sh
nice -n 10 python3.14 -I -B scripts/t1406_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch>/run1
nice -n 10 python3.14 -I -B scripts/t1406_review.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch>/run5
```

Each ran twice with exit code 0, and `cmp` found the outputs identical. The reviewed scripts were
read after the blind counts were pushed, and were not imported or run.

## Text

- `tasks.csv:184` and `results/t177_183.md:65` do not say that distance means the gap among kept
  pages.
- No printed number differs from the code's convention.

## Files

`plan.md`, `checks.csv`, `unstated.csv`, `readings.csv` (one change at a time), `pages.csv`,
`exploratory_ties.csv`, `blind.csv`, `blind_pages.csv`, `review.log`.
