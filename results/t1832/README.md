# T1832: the annealer under `llr` on T1814's three Naibbe ciphers

Issue #1440. A build task: no verdict. The result is the forecast in [`../t1832_forecast.md`](../t1832_forecast.md).
Plan: [`plan.md`](plan.md). Only T1814's three development ciphers were solved. No Voynich text, held-out cipher or
sealed target was loaded.

## Result

Blind `llr` solves read .98, .91 and .93 of letters on the plain, k/t-merged and four-shared ciphers (medians of 3
seeds). That passes the .30 dry-run gate on all three, at these seeds. Both controls passed.

![Letters recovered per cipher](t1832.svg)

| cipher | annealer seeds 0, 1, 2 | annealer median | Gibbs, T1814 | median less Gibbs | true splits |
|---|---|---:|---:|---:|---:|
| (a) plain | .9850, .9769, .9758 | .9769 | .9932 | -.0163 | .9947 |
| (b) k/t merged | .9084, .9084, .8904 | .9084 | .8949 | +.0135 | .9299 |
| (c) four shared | .9348, .9354, .9333 | .9348 | .9444 | -.0096 | .9498 |

## Deciding values against their bars

| check | value | bar | result |
|---|---|---|---|
| P1, T1807's blind `llr` seed 0 replayed | state sha256 `0fc74ff5…` | equal to T1807's file | passed |
| negative control, permuted key, 9 states | highest null mean .0544 | under .15 | passed |
| hashes of T1814's problems | all equal | `results/t1814/problems.sha256` | passed |
| solver inputs, `PYTHONHASHSEED` 0 to 4 | 1 distinct set | 1 | passed |
| repeat, 13 states and 3 outputs | 16 files identical | byte-identical | passed |
| gate dry run, (a) median | .9769 | .30 or more | passes |
| gate dry run, (b) median | .9084 | .30 or more | passes |
| gate dry run, (c) median | .9348 | .30 or more | passes |
| weakest effect, (a) lowest seed | .9758 | above chance .1164 | separated |
| weakest effect, (b) lowest seed | .8904 | above chance .1164 | separated |
| weakest effect, (c) lowest seed | .9333 | above chance .1164 | separated |

## Diagnostics, no bar

**The search stopped short of the truth.** All 9 found states score below their cipher's true-splits state under
`llr`. The gap is in nats; negative means the true state ranks higher.

| cipher | seed 0 | seed 1 | seed 2 |
|---|---:|---:|---:|
| (a) plain | -2,774 | -3,034 | -3,575 |
| (b) k/t merged | -974 | -853 | -783 |
| (c) four shared | -2,723 | -2,762 | -2,334 |

**The other reading of "truth-pinned state"** gives each unit its commonest true letter, with no search. Under it
(b) changes sign: the found states rank above that state.

| cipher | objective | seed 0 gap | seed 1 gap | seed 2 gap |
|---|---:|---:|---:|---:|
| (a) plain | -182,324 | -2,505 | -2,765 | -3,307 |
| (b) k/t merged | -201,000 | +1,138 | +1,259 | +1,329 |
| (c) four shared | -191,782 | -1,677 | -1,716 | -1,288 |

**Merged and shared units** stay the hard part. Blind reads on their tokens are .78 to .79 for (b) (true splits
.80) and .49 to .50 for (c) (true splits .51).

## Commands

Run from the worktree root. `<scratch>` is a folder outside the repo for the cipher files.

| command | exit |
|---|---:|
| `cd solver_obj && CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release` | 0 |
| `T1832_CIPHERS=<scratch> bash scripts/t1832_control.sh > results/t1832/control.log 2>&1` | 0 |
| `T1832_CIPHERS=<scratch> bash scripts/t1832_score.sh > results/t1832/score.log 2>&1` | 0 |
| `T1832_CIPHERS=<scratch> bash scripts/t1832_repeat.sh > results/t1832/repeat.log 2>&1` | 0 |
| `source scripts/t1832_env.sh; run results/t1832 truth` (with `T1832_CIPHERS` set) | 0 |
| `bash scripts/t1832_compare.sh`, first try | 1 |
| `bash scripts/t1832_compare.sh > results/t1832/compare.log 2>&1` | 0 |

The repeat writes to `results/t1832/repeat/`, which is not committed.

## What went wrong

- **The commonest-letter state folded `v` into `u`.** The letter model keeps them apart, and the plaintext has 400
  `v`. The first pass therefore reported objectives of -189,014, -206,356 and -198,052 for (a), (b) and (c)
  (commit `fe88988eb`). Those are wrong. The tables above use the fixed values. Letters read are the same, since
  T587's count treats `u` and `v` as one. No solve, score, control or bar reads this state. The fix came before
  the repeat rescored, and the first pass was rescored with it.
- **The compare script looked for the control's state under `control/`, not `tune/`.** Its first run exited 1 on the
  missing path. The fixed script compares all 16 files.
- **The plan's "truth-pinned state" was one of two readings.** Both are reported above. Neither has a bar.
