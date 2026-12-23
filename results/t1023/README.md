# T1023: replay of T394

**Supported.** The replayed `t394.md` and `run.log` are byte-identical to `results/t394/`, and every
number in F412 and F413 agrees with them. Full replay, no subset.

## Acceptance

Logged is the value in F412 or F413. Replayed comes from `replay/t394.md`.

| Row | Number | Logged | Replayed | Match |
|---|---|---|---|---|
| F412 | Voynich h2, ZL A / ZL B | 2.324 / 2.090 | 2.324 / 2.090 | yes |
| F412 | Voynich h2, IT2a A / IT2a B | 2.320 / 2.097 | 2.320 / 2.097 | yes |
| F412 | consonant-like units | 15 | 15 | yes |
| F412 | lowest median h2 at k=15 | 2.98 (German) | 2.980 (German) | yes |
| F412 | M k=15, range over languages | 2.98-3.30 | 2.980-3.299 | yes |
| F412 | M k=4, range | 2.59-2.84 | 2.590-2.837 | yes |
| F412 | H, range | 3.19-3.61 | 3.185-3.613 | yes |
| F412 | plain, range | 3.09-3.36 | 3.092-3.359 | yes |
| F412 | Voynich vowel-like glyphs | a e n o y (5) | a e n o y (5) | yes |
| F413 | H full: first / top 3 | 100% / 100% | 100% / 100% | yes |
| F413 | H full: q95, max, margin | .158, .224, .105 | .158, .224, .105 | yes |
| F413 | H core: first | 96% | 96% | yes |
| F413 | M full: first / top 3 | 92% / 92% | 92% / 92% | yes |
| F413 | M full: q95, max, margin | .287, .533, .123 | .287, .533, .123 | yes |
| F413 | A midline, French, ZL / IT2a | .186 / .201 | .186 / .201 | yes |
| F413 | A midline margins | .009-.017 | .009 (IT2a), .017 (ZL) | yes |
| F413 | B midline, Lithuanian, ZL / IT2a | .283 / .287 | .283 / .287 | yes |
| F413 | verdict by rule | no match, undecided | undecided in all four | yes |
| F413 | alphabetic Bible languages | 78 | 78 | yes |

## Commands

From the worktree root. `$WORK` is a scratch folder outside the repository.

| Command | Exit | Time |
|---|---:|---:|
| `nice -n 10 gtimeout 2700 uv run -q --no-project --with numpy python -I -B scripts/t394_vowels_fixed.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$WORK" ~/Source/voynich-log/dl results/t1023/replay/t394.md > results/t1023/replay/run.log 2>&1` | 0 | 463 s |
| `cmp results/t1023/replay/t394.md results/t394/t394.md` | 0 | |
| `cmp results/t1023/replay/run.log results/t394/run.log` | 0 | |
| `nice -n 10 gtimeout 1800 uv run -q --no-project --with numpy python -I -B scripts/t1023_count_langs.py` (same first four arguments, then `results/t1023/replay/nlangs.txt`) | 0 | |

`exit 0` was appended to `run.log`, as in the original. No old script was changed or copied.
`scripts/t1023_count_langs.py` is new: `t394.md` does not print the language count.

## Notes on the text

No number disagrees. One limit on F413's exploratory reading of B is not stated in the row.
"B's common words fit no language as such a cipher would" holds for the midline variant only.
In core mode B's nearest distances are .183 (ZL) and .178 (IT2a). Both are under the H core
own-language max of .196, though above its q95 of .130.

The replay uses the same code, seed and inputs, so it shows reproducibility, not independent support.
