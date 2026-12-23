# T1388: recount of T060 (issue #991)

**Verdict: supported.** All 36 deciding values match under the reviewed code's
conventions, and the call follows: every position is within 30% of the mean in A
and in B.

## Deciding values

| Rows | Count | Result |
|---|---:|---|
| Pair counts per position (exact) | 14 | all match |
| Excess per position (draw-based) | 14 | all within tolerance |
| F071 range ends | 4 | all within tolerance |
| Maximum deviation | 2 | within tolerance |
| Call (all within 30%) | 2 | yes |

| Language | Max deviation, T060 | Recount (1,000 draws) | Tolerance |
|---|---:|---:|---:|
| A | 25% | 17.0% | 17.1 points |
| B | 23% | 18.5% | 12.5 points |

The maximum deviation of a five-draw table is noisy, so its tolerance is wide.
T060's 25% and 23% come from its five fixed seeds; replaying those seeds gives
every excess and both deviations to the printed digit (diagnostic, not deciding).

Exploratory, tried after the results: over 200 independent five-draw tables the
maximum deviation passes 30% in 2.0% of A tables and in none of B
(`tables5.csv`). The call is not an artifact of T060's seeds.

## Loader

The judged loader deletes letters inside `{...}`, as the shared reader did when
T060 was logged. The committed `vx.lines` keeps them. Under it, with the same
tolerances (`checks.csv`, rows marked `[committed loader]`):

- 9 of 14 pair counts differ (A loses 38 pairs, B loses 42).
- One excess fails: A pair 5, T060 +0.114, recount +0.1291, tolerance 0.0110.
- The call is unchanged in A and B.

## Unstated steps

`unstated.csv` lists them; `toggles.csv` switches each one back alone to the blind
reading. T060's report and task row do not state the loader, the word filter, the
glyph unit, the sampling or the shuffle count. The blind first pass (`blind/`,
committed before the code was read) used EVA letters and stripped odd characters.
Its pair counts did not match T060's.

## Text slips

1. `results/t060.md:1`, `scripts/t060_edge_pos.py:11` and `findings.csv:72` say
   1,000-pair samples at every position. A pair 5 has 897 pairs
   (`results/t060.md:7`), so each of its samples is the whole cell.
2. `tasks.csv:61` says the languages are reported for reference.
   `results/t060.md` has no language rows. F071's note says they were not
   profiled.

## Commands

Run from the repository root, one process at `nice -n 10`, Python 3.14, standard
library only.

```sh
python3.14 -I -B scripts/t1388_recount.py ~/Source/voynich-log/dl results/t1388/blind
python3.14 -I -B scripts/t1388_checks.py ~/Source/voynich-log/dl results/t060.md results/t1388
```

Each was run twice with exit 0 and identical outputs (`run.log` for the judged
run). The input is `dl/ivtff/ZL3b-n.txt`, SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`, identical to
the copy T060 reads.
