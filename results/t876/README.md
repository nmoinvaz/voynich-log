# T876 · Does the m rise extend to the third-to-last word?

**Refuted at the gated strength.** Neither reading reached the registered .05 threshold.
Both counts are above expectation, each two events short of its cutoff. A smaller rise remains
possible. Comparing this result with T874 does not establish a sharp boundary between positions.

| Reading | Third-to-last | Earlier interior | Expected count | Upper p |
|---|---:|---:|---:|---:|
| ZL3b | 38/3,358 (1.13%) | 118/17,190 (0.69%) | 30.91 | .08044 |
| IT2a | 42/3,528 (1.19%) | 134/17,680 (0.76%) | 35.11 | .09981 |
| ZL3b without commas or gaps | 18/1,513 (1.19%) | 43/6,910 (0.62%) | 16.00 | .31115 |
| IT2a without commas or gaps | 32/2,931 (1.09%) | 98/14,911 (0.66%) | 27.25 | .16146 |

Only the first two rows decide. The first word and both final words are excluded.
The earlier share pools positions. The expectation gives each line one target slot, conditioning
on the number of retained words and m endings in that line. The inclusive upper tail assumes
independent permutations within lines. The readings overlap. See [scores](score.csv).

## Controls

| Reading | Cutoff | Null calls / 200 | Exact false rate | Plant calls / 200 | Exact power |
|---|---:|---:|---:|---:|---:|
| ZL3b | 40 | 13 | .03509 | 190 | .95382 |
| IT2a | 44 | 11 | .04752 | 198 | .97880 |

The [margins](margins.csv) matched both pilot hashes in the [plan](plan.md).
The [gate](gate.csv) passed with the [registered trials](trials.csv) before observing positions.
Deliberately keeping the second-to-last word failed the fixture.

## Deviations

Before loading the manuscript my [initial toy](failed-toy.txt) compared weights for distinct
flag assignments against raw counts of labeled slot choices. Constant lines multiply these counts
by a common factor. The corrected fixture exhausts word permutations independently and compares
normalized probabilities. The distribution code, data rule, seed and cutoffs are unchanged.
Use --mutate=raw on the gate command to reproduce the original failure.

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. Omit --verify to regenerate the CSV files. The mutation is expected to fail.

```sh
nice -n 10 python3 -I -B scripts/t876_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t876_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t876_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=offset
```
