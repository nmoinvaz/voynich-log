# T1203: replay of T600

**supported.** T600's committed script reproduces its result. All three files are byte-identical to the originals.

Full replay, no subset. scripts/t600_practice_hand.py ran unchanged, with its own seeds (60001, 6000), on origin/main
36229865. No wrapper, sed copy, pool or solver. Python through uv with numpy, one process, nice -n 10.

## Files

| File | results/t600 against results/t1203/replay |
|---|---|
| controls.json | byte-identical |
| controls.md | byte-identical |
| controls.log | byte-identical |

## Numbers

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| Hand 1 pages, words, blocks | 112, 10,447, 10 | 112, 10,447, 10 | yes |
| Hand 2 words, blocks | 10,773, 10 | 10,773, 10 (46 pages) | yes |
| Hand 3 words, blocks | 11,685, 11 | 11,685, 11 (31 pages) | yes |
| Shuffles with \|rho\| < .3 (control 1, FAIL) | 64.0% | 64.0% | yes |
| Planted trend median rho (control 2, pass) | +.62 | +.62 | yes |
| Hands scored | no | no, score refused | yes |
| Every other number in the three files | | | yes (byte-identical) |
| Hand 3 A-language words (plan.md:37) | 747 | 747 (f58r, f58v) | yes |

## Null values for 10 blocks

These have no committed script. scripts/t1203_compare.py enumerates all 10! = 3,628,800 orders.

| Value | Logged | Where | Exact |
|---|---:|---|---:|
| P(\|rho\| < .3) | .61 | results/t600/plan.md:59, findings.csv:684 (finding) | .6131 |
| P(\|rho\| < .3) | .615 | findings.csv:684 (check column) | .6131 |
| P(rho >= .6) | .036 | results/t600/plan.md:59 | .0367 |
| SD of rho | about .33 | results/t600/plan.md:59 | .3333 |
| 95th percentile of rho | .55 | results/t600/plan.md:60 | .5515 |

## Text notes

- findings.csv:684 gives .615 in its check column and .61 in its finding, as does plan.md:59. The exact value is
  .6131. The .615 is from 200,000 random permutations and is .002 high.
- plan.md:59 gives P(rho >= .6) = .036 and calls it "exact value, from 200,000 random permutations". The exact value
  is .0367, which rounds to .037.

Neither decides anything. Control 1 needs 90% and the exact null gives 61%.

## Commands

From the worktree root. ARGS is as in plan.md.

| Command | Exit | Time |
|---|---:|---:|
| t600_practice_hand.py ARGS controls > results/t1203/replay/controls.log | 0 | 74 s |
| t600_practice_hand.py ARGS score (prints "controls failed: not scoring") | 1, as expected | |
| t1203_compare.py WORKTREE > results/t1203/compare.log | 0 | |
