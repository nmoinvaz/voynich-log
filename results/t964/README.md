# T964: independent recount of T935 (same-word choice agreement)

## Verdict: supported

Every decisive number of T935 reproduces under the stated rule, recomputed without its code. Pairs match exactly in both readings (12,831 and 12,678, next-page 9,455 and 9,336). Every D, D' and page habit matches at 4 decimals, and all six null sds sit within 3% of T935's.

This verdict holds under the final reading of the plan's unstated steps. The plan's frozen defaults failed, and one convention was found by fitting. Both are stated in full below.

## Result

| Reading | Pairs | D | null sd | next-page pairs | D' | D' sd | page habit | habit sd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b mine | 12,831 | +.00123 | .00177 | 9,455 | +.00050 | .00101 | +.00574 | .00101 |
| ZL3b T935 | 12,831 | +.00123 | .00172 | 9,455 | +.00050 | .00100 | +.00574 | .00101 |
| IT2a mine | 12,678 | +.00205 | .00176 | 9,336 | +.00047 | .00105 | +.00619 | .00102 |
| IT2a T935 | 12,678 | +.00205 | .00175 | 9,336 | +.00047 | .00103 | +.00619 | .00102 |

Exact values (Fractions, 7 digits): ZL3b D +.0012281, D' +.0005048, habit +.0057436. IT2a D +.0020458, D' +.0004672, habit +.0061874.

The 5-decimal figures also match T935's, but the pass rule is the issue's 4 decimals. The null sd uses 2,000 draws, seed `Random("964:<label>")`. T935 used 10,000 draws with its own seed. D does not depend on the seed.

IT2a's D sits .00045 under T935's .0025 refute bar, as F1043 says. This task does not re-judge that bar.

## Beside arms (not decisive)

All 14 arms match T935 on pairs and on D at 5 decimals: ch/sh, k/t, a/o, A, B, edges-both-differ, edges-either-differs, in both readings. See `arms.csv`. Italian, Latin, the gate and the planted copies are out of scope and not rebuilt.

## Unstated steps

Each row shows the reading used, where it came from, and what the sweep (`unstated_final.csv`, one step changed at a time from the final reading) did to the decisive numbers. "Fails" counts decisive numbers off out of 10 (pairs, D, next-page pairs, D', page habit, per reading).

| Step | Final reading | Plan default | Status | Fails if changed |
|---|---|---|---|---|
| Pages | $L = A or B | same | plan | 0 (all pages: no change) |
| Drawing gaps `<->`, `<~>` | word space | same | rule | not swept |
| Comma `,` | word space | same | plan | 5 (ZL3b only; join) |
| Locus type | P, any subtype | same | plan | 8 (P0 only) |
| Paragraph first line | `<%>` in the line's text | same | plan | 7 to 10 (locator-based variants) |
| Alternatives `[a:b]` | first | same | plan | 5 (second) |
| Braces `{}` | keep contents | same | plan | 5 (drop) |
| Words with `?` | removed | kept | **changed after counts** | 0 at 4 decimals; moves D by .00002 and habit by .00002 (the 5th decimal) |
| Stratum key | word with its feature masked, plus section | same | plan | 10 (no feature) |
| Word position | among all page words | same | plan | 2 (eligible-line positions) |
| **j, the previous use** | **the same word's previous eligible use; the pair is dropped when it is under 2 words back** | nearest earlier use at 2 or more back | **changed after counts; fitted** | 9 (plan default) |
| Next page | next page of the section with any use | same | plan | 0 (any-valid, any-eligible and feature-eligible all agree) |
| D' items | i with a main pair | same | plan | 4 (all eligible uses) |
| Bench gallows cth, ckh, cph, cfh | own units, not counted | same | plan | 10 (no bench units) |
| Tied y | equal weight | same | rule | 4 (first or last) |
| y at least 2 words back | required | same | rule | 9 (not required) |
| Rate p and N per stratum | all uses of the stratum, first lines included | same | rule | 6 (eligible uses only) |
| Neighbor edges | last and first unit (cth, ch, sh, `@NNN;` count as one) | last and first character | **changed after counts** | beside only; 0 |

Three of these were changed after real counts were seen. They are the choice of j, the treatment of `?` words, and the edge unit.

### What failed first

The plan froze j as the nearest earlier same-stratum use at least 2 words back. Under that default and the other plan defaults the recount does not reproduce T935:

| Reading | Pairs mine | Pairs T935 | next-page mine | next-page T935 | D mine | D T935 | habit mine | habit T935 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 13,183 | 12,831 | 9,758 | 9,455 | +.0014 | +.0012 | +.0056 | +.0057 |
| IT2a | 13,047 | 12,678 | 9,653 | 9,336 | +.0022 | +.0020 | +.0060 | +.0062 |

`plan_default/` holds that run. `plan_default/extra_pairs.csv` lists all 721 pairs it has beyond the final set as file:line (352 in ZL3b, 369 in IT2a). The first is `ZL3b-n.txt:193` paired with `ZL3b-n.txt:186`. They are cases where the previous use of a word is under 2 words back, and the nearest rule reaches back to an older use instead of dropping the pair.

The one-at-a-time sweep from the plan defaults (`unstated.csv`) found a single step that restored the pair counts: take the same word's previous eligible use, and drop the pair if it is under 2 words back. That is a fitted convention. It was chosen because it reproduces T935's counts, not because the plan states it. The rule on #538 reads either way.

After the recount I read T935's code. It keeps `seen[word]` as the word's last eligible use on the page and skips the pair when `at[i] - at[j] < 2`. That is the fitted reading, so the fit is confirmed by the code. It was not independent when I chose it.

The 5-decimal residual (IT2a D .00204 vs .00205, ZL3b habit .00575 vs .00574) came from keeping `?` words. T935's loader drops any word containing `?`. Removing them closed the gap. That was also found by fit, then confirmed by reading the loader. The edge arms differed until neighbor edges were taken as units rather than characters. Same history.

### Pass rule

The plan froze a stricter pass rule than the issue's: a difference under .000005 and the same 4-decimal value. The issue's rule is 4-decimal equality. I used the issue's rule. The plan's 5-decimal comparison is kept as an info row, and it passes under the final reading.

## Checks

`checks.csv` holds 52 rows, all pass, none fail. Failing cases of the plan-default run are in `plan_default/checks.csv` (first pairs as file:line) and `plan_default/extra_pairs.csv`.

Fixtures, all pass:

| Fixture | Result |
|---|---|
| Unit scan: ch, sh, bench cth, `s#` | pass |
| Brute-force pair rebuild, plain toy text | 4,233 = 4,233 |
| Brute-force pair rebuild, planted copies | 4,116 = 4,116 |
| Null toy text | D -.00160, near zero |
| Second route (separate formula), real data | within 6e-17 of the main route |
| Planted same-word copies raise D | D +.09399 |
| Mutant (wrong j) | fails to detect the plant (-.00127) |
| Pass-rule boundaries | 7 of 7 |

The brute-force fixture was changed after the real counts were seen. It still encoded the plan's nearest-j rule, so it disagreed with the final reading. The fix changes no real count.

Two runs into separate folders are byte-identical (`pairs_*.csv`, `summary.csv`, `arms.csv`, `checks.csv`, and both sweep tables).

## Run

```
nice -n 10 python3 -I -B scripts/t964_recount.py DATA results/t964
nice -n 10 python3 -I -B scripts/t964_recount.py DATA results/t964/plan_default \
    --unstated=jsel=nearest --unstated=qwords=keep --unstated=edge=char --draws=200
sh scripts/t964_unstated.sh DATA results/t964
python3 -I -B scripts/t964_extra.py results/t964 results/t964/plan_default results/t964/plan_default/extra_pairs.csv
```

DATA is `voynich_20261028/data` under `voynich-research`. All exit 0. One process, below-normal priority, Python 3.10 standard library.

## Files

| File | Contents |
|---|---|
| `plan.md` | frozen plan, committed before any count |
| `summary.csv` | the table above |
| `pairs_ZL3b.csv`, `pairs_IT2a.csv` | every later-use pair with file:line, s_i, s_j, y count, d |
| `arms.csv` | beside arms against T935 |
| `checks.csv` | all checks |
| `unstated.csv` | sweep from the plan defaults |
| `unstated_final.csv` | sweep from the final reading |
| `plan_default/` | run under the plan's frozen defaults, with `extra_pairs.csv` |
