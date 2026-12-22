# T872 · Is the o preference specific to labels?

**Untestable.** Few multiword labels have a comparable running line on their page. Both readings
failed the registered power check. No matched first-slot contrast or comma-free contrast was scored.
T863 established a within-label pattern. Whether it exceeds a running-line pattern remains open.

| Reading | Eligible L | Eligible P | Mixed L | L matching page and n | L also matching k | Matched P | Variable strata |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 115 | 3,002 | 69 | 16 | 7 | 12 | 3 |
| IT2a | 120 | 3,529 | 80 | 12 | 11 | 16 | 5 |

Mixed means that some but not all words begin with o. Requiring equal k cost nine more labels
in ZL and one in IT. See [coverage](coverage.csv) and [margins](margins.csv).

| Reading | Null calls / 200 | Plant calls / 200 | Exact plant power | Significant X from | Maximum X |
|---|---:|---:|---:|---:|---:|
| ZL3b | 2 | 23 | 9.23% | 6 | 6 |
| IT2a | 9 | 93 | 45.51% | 7 | 8 |

The [plan](plan.md) requires at most 16 null calls and at least 160 plant calls in each reading.
The exact probability sums the fourfold tilted mass above the inclusive cutoff. See [gate](gate.csv)
and [synthetic trials](trials.csv). Both original T863 inventories and X values reproduced.
Gap, duplicate, bad-piece, constant and exhaustive fixtures passed. Removing a gap example triggered
the intended failure.

## Replay

From the worktree root with REPO pointing to the local voynich-research checkout, the first command
checks every CSV byte and exits 2 for insufficient power. Omit --verify to regenerate. The second
command deliberately fails the fixture.

```sh
nice -n 10 python3 -I -B scripts/t872_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t872_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=gap
```
