# T954 · Disputed word breaks in RF1b-er

**Supported.** RF joined more than two thirds of the disputed sites
in each direction. Both directions cleared the minimum of 50 sites.

**Descriptive split by source certainty.** Across both directions,
RF kept all 207 disputed definite breaks as doubtful spaces. It
removed 753 of 754 disputed doubtful breaks. The sole exception
was ZL's comma on **f89v2.22 after letter 52**, which RF kept as
a comma. No disputed break became a definite space in RF.

| Source with the break | Source mark | Sites | RF joined | RF comma | RF dot | Joined |
|---|---|---:|---:|---:|---:|---:|
| ZL | All | 131 | 118 | 13 | 0 | 90.08% |
| ZL | Definite | 12 | 0 | 12 | 0 | 0% |
| ZL | Doubtful | 119 | 118 | 1 | 0 | 99.16% |
| GC | All | 830 | 635 | 195 | 0 | 76.51% |
| GC | Definite | 195 | 0 | 195 | 0 | 0% |
| GC | Doubtful | 635 | 635 | 0 | 0 | 100% |

The overall difference between directions largely reflects how
often each source marked a disputed break as doubtful. The
[registered decision](plan.md) uses the two All rows alone.
The split suggests an editorial convention in the composite.
It cannot establish the production method, the correct spacing
in the manuscript or independent confirmation by another reader.

## Coverage

| Step | Excluded lines | Remaining lines |
|---|---:|---:|
| Shared numeric P keys | 0 | 4,119 |
| Drawing gap in any reading | 616 | 3,503 |
| Empty or nonalphabetic after rendering | 572 | 2,931 |
| Different case-folded letter streams | 1,137 | 1,794 |

Of the eligible lines, 680 contained at least one disputed site.
The [site list](sites.csv) gives each of the 961 decisions. An
offset counts letters preceding the break. A blank RF field means
joined. No otherwise disputed offset fell inside a GC unit.
[Coverage](coverage.csv) records a single exclusion reason per
line in the order above. A line may contribute to several rows
of the [summary](summary.csv).

T442's reader supplied the tokens. GC native units use the frozen
pooled T442b table. ZL and RF use their own letters. The three
concatenations must agree after lowercasing. Dots and commas both
count as boundaries. Sites where the sources agree on the presence
or absence of a break are outside this comparison. Results are
conditional on this mapping and line selection.

## Checks and replay

The [gate](gate.csv) at 5b38a3de verified the [inventories](inventory.csv)
and file hashes, checked the GC table against T442b, reproduced the
published ZL to RF1b-er baseline and caught the deliberate inversion.
The score also recounted disputed sites by attaching the preceding
separator to each letter and checking its position in its native unit.
That recount shares the parsed tokens, GC table and eligible lines
with the cumulative-offset calculation. Both stages verified byte for byte.

Run from the branch root. Omit `--verify` to regenerate the selected
stage. The score always verifies the gate.

```sh
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t954_gate.py "$DATA" --verify
nice -n 10 python3 -I -B scripts/t954_score.py "$DATA" --verify
```

This deliberate inversion must exit nonzero at the all-join fixture.

```sh
nice -n 10 python3 -I -B scripts/t954_gate.py "$DATA" --mutate=invert
```
