# T868 · Independent recount of T863

**Supported.** A recount written from T863's plan and README, sharing no code with it, reproduced every
count and every p value. The [checks](checks.csv) hold 98 rows, none failing. The [plan](plan.md) was
written before any check.

| Reading | Kept | Mixed | X | Expected X | Upper p | T863 |
|---|---:|---:|---:|---:|---:|---|
| ZL3b | 115 | 69 | 70 | 46.78 | 6.18e-9 | same |
| IT2a | 120 | 80 | 74 | 46.33 | 1.10e-10 | same |
| ZL3b, no commas | 79 | | 45 | 33.75 | 4.49e-4 | same |
| IT2a, no commas | 120 | | 74 | 46.33 | 1.10e-10 | same |
| Identical sequences | 46 | | 32 | 18.92 | 4.63e-7 | same |

Coverage (keys, duplicate, under two pieces, invalid, kept, mixed) and eligible words (1,072 and 945)
match exactly. All 235 per-locus (n, k) pairs in T863's margins.csv match, and both gate cuts (54, 55)
and the four exact call probabilities match to 8 digits.

## Controls (run before scoring, [controls.csv](controls.csv))

Toy exhaustive permutation, integer-weight convolution, Monte Carlo mean, a promote mutation (changes the
real kept counts to 119 and 122, so the mutation test is not vacuous), and hash-seed stability. All passed.

## Code read

* No later word is promoted in the scored path. `select(labels)` at scripts/t863_gate.py:49 uses the default
  `mutate=False`. The flag is only reached from the fixture at scripts/t863_gate.py:84.
* Set iteration cannot change a result. The `common` set at scripts/t863_score.py:38 is used for
  membership only (:42). Loci are iterated with `sorted()` at scripts/t863_gate.py:28.
* Gap marks: `<->` becomes a word break in the chain (scripts/t409_label_closers.py:26), and 9 kept loci
  contain it. `<~>` is deleted, which would join words (scripts/t840_gate.py:63, t409_label_closers.py:26).
  None of the 6 `<~>` in ZL3b-n.txt are in L loci (lines 1416-1422, all P loci) and IT2a has none.
  No parse here joins words across a gap mark, so there is no failing case. The joining is latent.

## Limits

* The locator rule (optional marker among `@ + = * & ~`, then L) comes from T409's script and T840's
  plan, since T863 only refers to it. A different reading of that rule is outside this check.
* Gate call counts (8, 200, 2, 200) depend on Random(863) and were not reproduced. Their consistency with
  trials.csv (call equals X at or above the cut, 200 rows each) was checked.
* This confirms arithmetic and selection. It does not address whether the uniform-permutation null suits labels.

## Replay

```sh
nice -n 10 python3 -I -B scripts/t868_recount.py dl/ivtff results/t863 results/t868
nice -n 10 python3 -I -B scripts/t868_compare.py results/t863 results/t868
```
Add `--promote` to the first for the mutation run (writes `mine_*_promote.csv`).
