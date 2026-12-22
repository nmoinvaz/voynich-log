# T873 · Displaced line openings

**Untestable.** The comparison of later P1 and P0 openings did not reach the required power
in either reading. The observed y/t split and its gap-free sensitivity were left unmeasured.

| Reading | T322 stacked | T322 displaced | Numeric P0/P1 | Later | Eligible | Mixed pages | P1 kept | P0 kept |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 3,184 | 65 | 3,908 | 3,210 | 3,173 | 6 | 50 | 101 |
| IT2a | 3,174 | 66 | 3,907 | 3,201 | 3,185 | 6 | 51 | 106 |

The first two columns reproduce T322's pair counts with its own parser. The remaining columns
count individual loci with T442 boundaries, including both drawing marks, on ZL A/B pages.
Only pages with both subtypes enter the test. See [coverage](coverage.csv) and [margins](margins.csv).

| Reading | Null calls / 200 | Plant calls / 200 | Exact plant power | Largest significant X |
|---|---:|---:|---:|---:|
| ZL3b | 3 | 106 | 57.23% | 5 |
| IT2a | 3 | 110 | 57.42% | 5 |

The [plan](plan.md) allows at most 16 false calls and requires at least 160 plant calls.
The [synthetic trials](trials.csv) sample from exact page-conditioned count weights. The
[gate](gate.csv) gives the exact probabilities by summing the same weights. Counting negatives
on P1 reverses the tail, so fourfold weight per negative is proportional to 4^(-X).
Both start markers, both gaps, unreadability, page selection and the exhaustive toy passed.
Promoting the second word after an unreadable first token failed as intended.

## Replay

From the worktree root with REPO pointing to the local voynich-research checkout and DATA
to the dl directory, verification checks every CSV byte and exits 2 for insufficient power.
Omit --verify to regenerate. The mutation deliberately fails the fixture.

```sh
nice -n 10 python3 -I -B scripts/t873_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t873_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=promote
```
