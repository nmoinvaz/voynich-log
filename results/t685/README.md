# T685 · Later-line opening patterns recur across hands

**Shared for all three initials.** In ZL3b, words beginning with y or t
open later lines more often than expected from shuffling words within
each line. Words beginning with ch open them less often. Each result
holds separately for hands 1, 2 and 3. Hand 5 also qualifies for y,
just meeting the power requirement. IT2a shows the same directions.

[Registered plan](plan.md) · [Power checks and trial counts](gate.md) ·
[Both readings and exact tails](tables.md)

![ZL3b opening shares in each hand against the within-line expectation](t685.svg)

## Which hands qualify?

The denominator is all occurrences of words with that initial on lines
after the first in a paragraph. For example, 192 of hand 3's 384
y-initial words open such a line. The table shows observed and expected
shares side by side. An asterisk marks cells left out of the decision.

| ZL hand | Later lines | y observed / expected | t observed / expected | ch observed / expected |
|---|---:|---:|---:|---:|
| 1 | 1,250 | 37.90% / 15.57% | 29.33% / 14.81% | 4.43% / 14.51% |
| 2 | 1,063 | 33.71% / 12.23% | 36.32% / 11.10% | 1.98% / 11.20% |
| 3 | 888 | 50.00% / 11.04% | 32.76% / 10.99% | 1.75% / 10.59% |
| 4 | 0 | — | — | — |
| 5 | 78 | 23.73% / 10.94% | 33.33% / 9.66%* | 1.68% / 10.81%* |

Each testable result has a one-sided exact p below .01. Hand 5's y
count is 14 of 59 against 6.45 expected (p = .00213). Its small
sample merits particular caution. The two readings differ by one
successful plant at the cutoff. Their exact chances of detecting the
same fixed change are similar.

| Hand 5, y | Detected | Exact detection probability | Unplanted calls | Exact false-call probability | Decision use |
|---|---:|---:|---:|---:|---|
| ZL3b | 16/20 | 80.38% | 0/20 | 0.646% | Included |
| IT2a | 15/20 | 80.91% | 0/20 | 0.664% | Excluded |

The rule uses the committed trial results. Hand 5's t and ch cells
remain descriptive even though the observed differences are large.
The effect cannot be assigned to one hand alone. The test does not
separate handwriting from section, language or layout, or establish
a common cause. IT2a describes the same manuscript.

## Samples and checks

Use [T632](../t632/t632.md) for line selection and initial glyphs,
and [T668](../t668/t668.md) with the ZL page headers for hand assignment
in both readings. Paragraph ends are included when they follow another
line. Hand 4 has no later lines under this map. The first metadata check
found that T632 reads a literal `@` for f115r while T668 leaves the
hand unset. Account for that specific marker as unassigned. Each reading
loses 32 later lines in hand comparisons. All lines remain in the pooled
check. The line counts agree with T668 and the pooled counts with T632.

If k of n words on a line start with the glyph, an exchange gives that
opening probability k/n. Multiply the two-outcome polynomials using
integers and normalize to obtain the exact distribution of the sum.
The mean and variance equal T632's sums of p and p(1−p). Use inclusive
upper tails for y and t and lower tails for ch. The z column is a
difference in shuffle SDs.

On each fresh within-line exchange, move the count by half the pooled
ZL share difference times the cell's token count, rounded to a whole
number. Exchange an opening with an eligible word on each chosen line.
The exact probability sums the weight of starting counts that can
reach a significant count after this change. Every integer between
the forced minimum and possible maximum is attainable. Use a change
of zero for the false-call probability. Both probability columns in
[the gate](gate.md) are descriptive and rounded for display.

Unplanted p below .01 appeared twice in 20 for ZL hand 3 y and
IT2a hand 5 t. Their exact per-draw probabilities were 0.6684% and
0.9946%. No false-call cutoff was specified. All other cells had
at most one such call. The gate was committed at `c269c0b` before
scoring, following plan `f1dfbcb`.

## Reproduce

Use the local T632 inputs and NumPy. Run from the worktree root.
Both reports reproduced byte for byte. The third command uses the
same T632 line reader, reads each transcription's hand labels directly
and checks the reported counts, tails and both control probabilities
by floating-point convolution in all 24 nonempty cells.

```sh
PY=~/Source/negative-mass/.venv/bin/python3
DATA=~/Source/voynich-log/dl
REPO=~/Source/voynich-research
nice -n 10 "$PY" -I -B scripts/t685_shares.py "$REPO" "$DATA/bible" scripts "$DATA" gate | diff -u results/t685/gate.md -
nice -n 10 "$PY" -I -B scripts/t685_shares.py "$REPO" "$DATA/bible" scripts "$DATA" score | diff -u results/t685/tables.md -
nice -n 10 "$PY" -I -B scripts/t685_check.py "$REPO" "$DATA/bible" scripts "$DATA"
nice -n 10 python3 -I -B scripts/t685_graph.py
```

Each deliberate error stopped at the intended check. Append an option
to the specified command before any pipe.

| Command | Option | Rejected error |
|---|---|---|
| gate | `--mutate=hand` | Pool pages under hand 1 |
| gate | `--mutate=moments` | Drop a toy permutation hit |
| gate | `--mutate=plant` | Lose a word in an exchange |
| gate | `--mutate=decision` | Count an untestable hand |
| score | `--mutate=pooled` | Alter the pooled count |
| t685_check.py | `--mutate=power` | Shift the control by an extra count |
