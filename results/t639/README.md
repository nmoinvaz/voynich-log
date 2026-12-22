# T639 · Too little power to distinguish ordering from clustering

The controls failed before manuscript scoring. The shortage of detections
already occurs in each separate contrast. Requiring both makes it worse.

| Reading | Section | Target q above ch | Direction / 20 | Spacing / 20 | Both / 20 | Cluster false calls / 20 |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | A | 28 | 6 | 3 | 2 | 0 |
| ZL3b | B | 22 | 7 | 1 | 1 | 0 |
| IT2a | A | 27 | 5 | 2 | 1 | 0 |
| IT2a | B | 21 | 6 | 3 | 0 | 0 |

[Plan](plan.md) · [Control counts and expectations](tables.md) · [T636 descriptive pairs](../t636/tables.md)

Every plant reached the nearest integer to twice the expected forward
count. No section reached the required 18 joint detections out of 20.
Every clustering control reached the same forward count. The absence of
joint false calls on these controls says little given the low sensitivity.

The direction test compares against the reverse pair. The spacing test
compares against a pair with one intervening line and uses only shared
role combinations in longer paragraphs. The plant raises the number
of forward adjacent pairs across all paragraphs. It leaves the reverse
and skipped counts unconstrained. It can also add pairs outside the
spacing test's subset. Thus doubling the forward count need not double
either contrast. The descriptive excess remains unexplained. The rule
withholds both primary and exploratory manuscript measurements, including GC.

## Checks

A short two-paragraph page matched direct counts and expectations across
all restricted orders. The ordered controls kept page and role margins.
The clustering controls mixed q and ch in randomly chosen paragraphs,
then filled the remaining positions at random. Their page and role margins
can change, so each uses its own baseline. Every control kept the inventory
of line initials. The tail test counts ties, including differences up to
1e-12 from rounding. This numerical safeguard left the table unchanged.

From this worktree with NumPy and the standard sibling checkouts, run

```sh
nice -n 10 python3 -I -B scripts/t639_direction.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl > /tmp/t639-repeat.md
status=$?
test "$status" -eq 1 && diff -u results/t639/tables.md /tmp/t639-repeat.md
```

Exit 1 follows the completed calibration table. The separate deliberate
errors `--mutate=weight`, `--mutate=self` and `--mutate=tail` stop earlier.
