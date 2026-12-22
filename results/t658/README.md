# T658 · Seven directed pairs of line openings replicate

**Few under the amended rule.** Seven of 89 eligible pairs occur more often
than expected in both ZL3b and GC2a after Benjamini-Hochberg correction at
.05 within each reading. All seven also pass in IT2a. They include the four
pairs singled out in T586. The numbers below are observed counts divided
by exact means for adjacent openings within paragraphs.

| Upper line | Lower line | ZL3b | GC2a | IT2a |
|---|---|---:|---:|---:|
| y | o | 1.272 | 1.308 | 1.294 |
| y | d | 1.280 | 1.248 | 1.286 |
| o | q | 1.392 | 1.377 | 1.399 |
| d | q | 1.361 | 1.314 | 1.362 |
| s | q | 1.260 | 1.298 | 1.288 |
| q | ch | 1.698 | 1.603 | 1.734 |
| q | sh | 1.635 | 1.542 | 1.615 |

[Plan and frozen eligibility](plan.md) · [Amendment](amendment.md) · [Full tables](tables.md)
· [Prior reports of these patterns](../t647/prior.md)

Five pairs involve q. The remaining two have y above either o or d.
The pairs could occur in different paragraphs. Their separate frequencies
do not establish that they form longer runs. All readings are of the same
pages and the GC conversion used ZL and IT2a.

## Why the amendment matters

The [original control](controls.md) **failed**. Raising a pair count by
swapping middle lines also changes neighboring pairs. Each upper and lower
class total stays fixed, so extra occurrences of a pair must be offset by
reductions elsewhere in its row and column. Of 28 additional calls, 25
were shortages sharing a row or column with a planted excess.

After the control audit and before manuscript scoring, the coordinator
specified a stricter definition of displacement. A deficit is excluded
only when a passing excess in the same row or column has a strictly
smaller raw two-sided p. The threshold for additional calls stayed at one
per trial on average. Trial 19's shortage of sh above q shared a column
but had a smaller p than the planted excess, so it still counted.

| ZL controls | Result |
|---|---:|
| Trials recovering all three excesses | 20/20 |
| Unplanted trials with no calls | 19/20 |
| Original additional calls per trial | 1.40 |
| Displaced calls | 24/28 |
| Remaining additional calls per trial | 0.20 |
| Single pairs reaching 16/20 detections at 1.70 times expectation | 51/89 |

Ten pairs passed in the same direction in ZL and GC before filtering.
The three deficits were q above t, y above q and s above ch. All met
the displacement rule. This classification changes the verdict and
does not establish what caused each deficit. The amended control reused
the calibration draws, so it is not an independent validation.

The single-pair controls fix the forward count to the nearest integer at
1.70 times expectation. Only the other counts and BH cutoff can vary.
These recovery rates describe those plants. They do not estimate power
against every effect size. Fourteen pairs could not reach their target
with the fixed inventories. Absence from the list is weak evidence for
a pair with low sensitivity.

## Checks and reproduction

The screen used the unordered inventories and fixed endpoints. All eligible
means agreed with the exact forward distributions in all readings. We kept
the first, second and last lines fixed and used T643's exact recurrence.
Both tails include ties. The two-sided value doubles the smaller tail
and caps it at one. T644's upper orientation tail is descriptive.
The q and ch reference counts reproduced, as did both control runs and
the complete score tables. A separate rank calculation checked the BH
cutoff on planted and manuscript data.

From this worktree with NumPy, the T442 cache and standard sibling checkouts, run

```sh
nice -n 10 python3 -I -B scripts/t658_screen.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t658_pairs.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl --original > /tmp/t658-original.md
status=$?
test "$status" -eq 1 && diff -u results/t658/controls.md /tmp/t658-original.md
nice -n 10 python3 -I -B scripts/t658_pairs.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t658/tables.md -
```

The original control exits 1 as planned. For deliberate failures use
`--mutate=self` with the screen. Use `--mutate=bh`, `--mutate=reverse`,
`--mutate=target`, `--mutate=cutoff` or `--mutate=tie` with the pair script
before the pipe.
