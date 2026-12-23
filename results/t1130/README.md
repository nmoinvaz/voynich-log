# T1130 · Do the same positions share opening glyphs?

**Exploratory, untestable.** Both readings fall short of the registered
power requirement. The alignment does not stand out clearly against rotations,
and this test cannot rule out a positional pattern.

| Reading | S | Mean over rotations | Upper p | Power |
|---|---:|---:|---:|---:|
| ZL3b | 34.250 | 33.575 | .270 | .2692 |
| IT2a | 32.125 | 31.800 | .386 | .2454 |

S sums the mean number of matching positions over the six pairs of
different layouts. Its maximum is 60. The null rotates all pages of
one layout together, keeping 10+5 fixed. The tail includes ties among
all 1,000 relative rotations. A frequent opening can match even under
rotation. Both readings describe the same pages.

**Post hoc observation.** All eight labels in position 3 begin with o,
as do all eight in position 4, in both readings. In each reading 60 of
the 80 labels start with o. The two positions were noticed after looking
at [the slot table](slots.csv). The registered test addresses the whole
sequence. Its p does not apply to the most striking pair of positions.

## Descriptive checks

| Reading | S excluding slot 1 | Rotation mean | Upper p |
|---|---:|---:|---:|
| ZL3b | 29.000 | 30.3775 | .793 |
| IT2a | 29.625 | 28.8225 | .346 |

Within a repeated layout, compare each pair of pages with one member
rotated through all ten starts. Units are matching openings per pair.

| Layout | Pairs | ZL observed | ZL rotated | IT observed | IT rotated |
|---|---:|---:|---:|---:|---:|
| 10+5 | 6 | 7.00 | 6.88 | 7.33 | 7.32 |
| 4+16+10 | 1 | 3.00 | 3.00 | 3.00 | 3.10 |

## Gate

Commit 1cc315c2 froze the [plan](plan.md), [checks](checks.csv) and
[gate](gate.csv) before unmasking. A one-slot shift breaks the tiny
enumeration. The seeded pattern here is deterministic. At p <= .05,
uniform phases call .037 on the synthetic pattern and .049 on each real
set. Giving phases weights proportional to 2^S yields .99915 call mass
on the plant. Both real values are below .8. Power is specific to that
weighting. The gate enumerates every phase with 60-digit decimal weights.
The unmasked distribution matches the masked histogram exactly.

## Implementation details left open

| Step | Choice |
|---|---|
| Group selection | Same numeric L locators, header resets and intervening non-L breaks as T1125. Match T495 on every zodiac page. |
| Mask | Replace each cluster by its lexicographically smallest simultaneous rotation before measuring power. |
| Unknowns | No match even for two unknowns. All opening slots were readable. |
| Equal weighting | Sum the six averages, using exact fractions. A common rescaling would change power under 2^S. |
| Index 1 | Drop it after each rotation with 10+5 anchored. This secondary statistic depends on that anchor. |
| Slot details | The opening counts column was added after reviewing per-position match totals. No selected-position test. |

## Replay

From the worktree root run the following. Read only
`$DATA/ivtff/ZL3b-n.txt` and `$DATA/ivtff/IT2a-n.txt`.
No solver (last revision 73d38a1c). I previously counted these groups in T1125.

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1130_recount.py --gate --verify
nice -n 10 python3 -I -B scripts/t1130_recount.py --verify
nice -n 10 python3 -I -B scripts/t1130_recount.py --mutate
```

Both tables at the gate and all score outputs match on replay.
Omit the verification flags to regenerate. The mutation must exit 1.
