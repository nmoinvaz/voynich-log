# T1380: recount of T318

**Verdict: supported.** All 59 deciding values match and the call follows: Voynich z1 >= 3 in A and B, every position-only seed z1 < 3. The planted rows are taken as printed.

| Text | Pairs lag 1 | MI lag 1 | z1 | zd |
|---|---:|---:|---:|---:|
| Voynich A, T318 | 914 | 0.4339 | 8.08 | 3.60 |
| Voynich A, recount | 914 | 0.4339 | 8.08 | 3.60 |
| Voynich A, recount, other null seed | 914 | 0.4339 | 8.27 | 3.55 |
| Voynich B, T318 | 1180 | 0.4031 | 9.78 | 5.44 |
| Voynich B, recount | 1180 | 0.4031 | 9.78 | 5.44 |
| Voynich B, recount, other null seed | 1180 | 0.4031 | 10.02 | 5.27 |

The ten position-only rows match to the last printed digit (z1 -1.90 to 1.60).

## Blind pass

`first_pass.json`, committed before the reviewed code was opened, did not reproduce the values: A 946 pairs, z1 9.63, zd 4.55; B 1209, 10.75, 5.34. The call was the same. `unstated.csv` lists the steps and the effect of each. The values match only under the reviewed code's conventions.

## Loader

The committed loader (brace letters kept) reproduces every printed value, so it judges. Deleting `{...}` does not: A 912 pairs, MI 0.4289; B 1185, 0.4092. Both calls are unchanged under that reading.

## F321 scratch numbers (not deciding)

21 rows fail as planned. F321 (`findings.csv` line 322) does not say which null or pairs these used.

- **Post hoc, exploratory:** T317's pairs against T317's within-paragraph shuffle match all 22 of the z values, cell counts and expected counts. The z values are within tolerance, not exact (A first glyph 6.66 for 6.10, B 8.54 for 8.75).
- So these numbers are not measured against T318's position null. Under that null with T317 pairs, A first-glyph z is 8.08, and A expected counts are 36.2, 10.3 and 32.3 for F321's 35.7, 12.0 and 40.0.
- **Not reproduced:** the in-line ratios o->q .75-.91 and d->q .55-.96. Adjacent words on paragraph lines give .78-.88 and .70-.99.

## Text slips

No wrong number in `results/t318.md`. In F321, the missing null above.

## Limits

The position-only tolerances are wide (pairs +-79 to 98, z +-5.4 to 5.6) because they allow for a different redraw. They did not come into play: the reviewed seeds give exact matches.

## Runs

From the worktree root, each under `nice -n 10 python3.14 -I -B`. Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

| Command | Exit | Note |
|---|---:|---|
| `scripts/t1380_recount.py results/t1380/first_pass.json --full-deleted` | 0 | blind pass, run once |
| `scripts/t1380_reviewed.py results/t1380/reviewed.json` | 0 | run twice, `cmp` equal |
| `scripts/t1380_explore.py results/t1380/explore.json` | 0 | run twice, `cmp` equal |
| `scripts/t1380_check.py` | 0 | run twice, `cmp` equal |
