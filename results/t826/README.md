# T826 · Do recurring three-word strings align within the line?

[Issue 429](https://github.com/nmoinvaz/voynich-log/issues/429) · [Plan](plan.md) ·
[Gate](gate.csv) · [Synthetic trials](trials.csv)

**Untestable.** Neither reading met the required plant detection rate. The
audit stopped before calculating any observed distance, null mean, effect
or p-value for B or A. The alignment question remains open.

| B reading | Negative calls / 100 | Plant detections / 100 | Gate |
|---|---:|---:|---|
| ZL3b | 6 | 78 | Fail |
| IT2a | 3 | 71 | Fail |
| Required per reading | At most 10 | At least 80 | Both conditions |

## What was tested

The statistic averages the distance between the relative midpoints of
copies of the same three-word string on different pages. Each distinct string
gets equal weight. Positions use word counts along the filtered line.

For the controls, the script separately sorted each page's string list and
position list. This discarded the original associations before assignment.
A negative randomly permuted the positions within each page. For a plant,
each string had a 75% chance of receiving one common random rank key across
pages. All other occurrences had independent keys. The sorted keys determined
which slots took the page's sorted positions, with random tie breaks. Sharing
a rank key does not guarantee equal positions across pages.

Each trial used 999 independent shuffles. Ties counted in the lower tail.
Both readings met the negative limit. The shortfall is in sensitivity to the
specified plant. No threshold or seed was changed.

## Inventory and checks

[Reproductions](anchors.csv) recover T790 V0 counts and X, T805's B distinct
counts and the T824 shared occurrences. A and pooled counts are checks only.
The [toy](toy.csv) exhausts all 12 indexed assignments, preserving multiplicity
for tied positions. Integer scores matched a separate calculation with exact
fractions. Deliberately broken pair weights and tie handling both failed.

| B inventory | ZL3b | IT2a |
|---|---:|---:|
| Pages with repeats | 33 | 31 |
| Distinct repeated strings | 54 | 50 |
| Repeated slots | 120 | 112 |
| Slots with another position available | 109 | 102 |
| Pages with one repeated slot | 11 | 10 |
| Cross-page occurrence pairs | 82 | 75 |
| Pairs with both endpoints on singleton pages | 0 | 2 |
| Fixed fraction of pair weight from those endpoints | 0 | 2/75 |
| Upper bound on the remaining contribution to D | 1 | 73/75 |

The [coverage table](coverage.csv) uses only the separate inventories.
The two singleton endpoints of a pair cannot move in the shuffle.
The bound follows from each distance lying between zero and one.
The actual fixed contribution was left unmeasured.

## Reproduction

Run from the worktree root with the original T790 data cache. The gate
script accepts only the two separate inventories for its simulations.
The command below reproduces the stop. The final invocation checks the
stored control results without overwriting them.

```sh
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t826_position.py "$DATA"
nice -n 10 python3 -I -B scripts/t826_gate.py "$DATA"
nice -n 10 python3 -I -B scripts/t826_gate.py "$DATA" --verify
```

To exercise the negative checks, append `--mutate=weights` or `--mutate=ties`
to the position command. Each exits nonzero before loading manuscript files.
All five CSV files and [status](status.txt) replayed byte for byte.
