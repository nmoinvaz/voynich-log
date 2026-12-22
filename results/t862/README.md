# T862 · Plume and loop disagreement

**Refuted at the gated strength.** ZL3b and IT2a show no excess of plume disagreements under the
registered one-sided test. The pooled plume count is below its page-conditioned expectation.
A and B lean in different directions descriptively. The upper-tail test does not test the reverse claim.

| Sample | Pages with sites | Plume disagreements | Loop disagreements | Expected plume | Upper p |
|---|---:|---:|---:|---:|---:|
| A+B, deciding | 196 | 42/9,393 (0.447%) | 58/9,218 (0.629%) | 49.77 | .955445 |
| A | 114 | 24/3,460 (0.694%) | 14/2,476 (0.565%) | 21.24 | .223336 |
| B | 82 | 18/5,933 (0.303%) | 44/6,742 (0.653%) | 28.53 | .998145 |
| A+B, no comma in either | 195 | 25/6,548 (0.382%) | 41/6,343 (0.646%) | 33.19 | .986956 |

The test conditions on each page's total disagreements and numbers of sites in the two families.
It counts ch/sh and k/t differences only where the rest of the word matches after collapsing both families.
The exact tail includes ties. It assumes exchangeable flags within pages. Sites in one word may be dependent.
Agreement here cannot establish which reading is accurate or how often the families are lost altogether.

## Coverage

| Pooled selection | Count |
|---|---:|
| Numeric P keys in either file on ZL A/B pages | 4,024 |
| Without a unique pair | 1 |
| Unequal token counts | 1,145 |
| Equal token counts | 2,878 |
| Corresponding words | 23,499 |
| Both readable | 23,284 |
| Matching collapsed sequences | 21,832 |
| With at least one site | 15,687 |

See [coverage](coverage.csv), [page counts](pages.csv) and [scores](score.csv). The comma exclusion
precedes the token-count filter. Multiple sites in a word count separately.

## Controls

The [plan](plan.md) and [gate](gate.csv) precede the observed split. Both self-copies had zero flags.
Swapping readers preserved the results. Bench and multi-site examples passed, as did enumeration
of the two-page toy. Corrupting its last weight triggered the check.

| Flag allocation | Calls out of 200 | Required | Exact call probability |
|---|---:|---:|---:|
| Uniform | 7 | <=16 | .036279 |
| Fourfold plume tilt | 200 | >=160 | .999999 |

The first significant pooled count was 59. The [trials](trials.csv) use only the [page margins](margins.csv).
The control establishes sensitivity at the planted tilt. Smaller differences can escape detection.

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. Omit --verify to regenerate the CSV files. The mutation is expected to fail.

```sh
nice -n 10 python3 -I -B scripts/t862_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t862_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t862_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=tail
```
