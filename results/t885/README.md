# T885 · Short final paragraphs occur less often than expected

**Refuted at the gated strength.** Neither reading shows the predicted excess of short
final paragraphs. Both point in the opposite direction. The registered test uses only
the upper tail. The shortage is a descriptive observation, with no second verdict.

| Reading | Page edge | Short / pages | Expected count | Share | Expected share | Exact upper p |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | Last | 33 / 131 | 61.78 | 25.19% | 47.16% | .9999999891 |
| IT2a | Last | 49 / 136 | 64.62 | 36.03% | 47.51% | .9985173624 |
| ZL3b | First | 69 / 131 | 61.78 | 52.67% | 47.16% | .1026654 |
| IT2a | First | 64 / 136 | 64.62 | 47.06% | 47.51% | .5813470 |

Only the last paragraph decides. First paragraphs show no comparable shortage.
The two readings share pages and differ in their paragraph marks. These figures alone
cannot tell whether the scribe planned the layout or the readers placed boundaries differently.

## Sample and controls

Use T784's numeric folios, language A or B, hands 1 through 5, outside quire 20.
A paragraph is short if its P-line count falls strictly below its own page mean.
Ties stay in the denominator. Exchange paragraph lengths within each page.
On a page with k short paragraphs among n, either edge has probability k/n.
The exact distribution of the total comes from convolving the independent page distributions.

| Reading | T784 adjacent pairs | Variable pages | X cutoff | Null calls / 200 | Exact false calls | Plant calls / 200 | Exact power |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 251 | 119 | 71 | 10 | .049922 | 194 | .975735 |
| IT2a | 282 | 127 | 75 | 11 | .034477 | 196 | .971481 |

The [plan](plan.md) fixes the plant at twice the odds of a short closing paragraph.
Both T784 pair totals and the [margin hashes](margins.csv) matched. All toy permutations
and tied lengths passed. Swapping the scored end failed the fixture as intended.
The [controls](gate.csv) were committed at 40d71c31 before the [scores](score.csv).

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. Omit --verify to regenerate the CSV files. The mutation is expected to fail.

```sh
nice -n 10 python3 -I -B scripts/t885_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t885_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t885_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=end
```
