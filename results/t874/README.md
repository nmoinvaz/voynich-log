# T874 · Final m rises before the last word

**Supported.** Both readings have more m endings on the second-to-last word than expected from
the interior words of the same lines. This also holds when lines with commas or drawing gaps
are excluded. No last word contributes an m to the comparison.

| Reading | Penultimate | Earlier interior | Expected penultimate count | Upper p |
|---|---:|---:|---:|---:|
| ZL3b | 68/3,580 (1.90%) | 157/20,770 (0.76%) | 38.43 | 1.35e-7 |
| IT2a | 72/3,763 (1.91%) | 176/21,443 (0.82%) | 42.25 | 2.76e-7 |
| ZL3b without commas or gaps | 32/1,689 (1.89%) | 61/8,599 (0.71%) | 20.09 | .001290 |
| IT2a without commas or gaps | 61/3,162 (1.93%) | 130/18,073 (0.72%) | 34.09 | 2.04e-7 |

Only the first two rows decide. See [scores](score.csv). The raw earlier share pools slots.
The expectation instead gives each line one penultimate position, with probability k/n of m
given its k such endings among n interior words. The exact inclusive tail assumes independent
within-line permutations. The same lines may occur in both readings.

The effect extends at least one position inward. The test cannot distinguish a gradual rise
from a special penultimate position, or rule out a short final piece separated by a confident
word boundary. It measures recorded positions, without estimating distance to the physical edge.

## Controls

Both [pilot hashes](plan.md) matched [the frozen counts](margins.csv). The unscored toys
checked edge removal, both gap symbols, commas and unreadable exclusion. The convolution matched
exhaustive permutations. Intentionally retaining the last word failed the fixture.

| Reading | First significant X | Exact false-call rate | Null calls / 200 | Exact power | Plant calls / 200 |
|---|---:|---:|---:|---:|---:|
| ZL3b | 48 | .04559 | 4 | .98876 | 198 |
| IT2a | 52 | .04827 | 12 | .99289 | 199 |

The [gate](gate.csv) passed in both readings before the split. The [trials](trials.csv)
used a twofold tilt per penultimate m with fixed line totals.

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. Omit --verify to regenerate the CSV files. The mutation is expected to fail.

```sh
nice -n 10 python3 -I -B scripts/t874_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t874_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t874_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=end
```
