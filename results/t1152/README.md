# T1152: replay of T506 (issue #755)

**Verdict: supported.** T506 reproduces exactly on its own committed scripts. Every number in F577 matches, and all 22
poured texts are byte-identical to the committed copies.

## Commands

Run from the worktree root. Plan: `plan.md`, committed in 48fd7587 before the run.

| Command | Exit | Seconds |
|---|---:|---:|
| `scripts/t1152_run.sh`, step `t506` (`t506_quire_stock.py`) | 0 | 2 |
| `scripts/t1152_run.sh`, step `t506_graph` (`t506_graph.py`) | 0 | 0 |
| `python3.14 -I -B scripts/t1152_compare.py` (output in `compare.log`) | 0 | - |

No old script is patched or copied. Added: `scripts/t1152_run.sh`, `t1152_time.py`, `t1152_compare.py`. The script runs
under `PYTHONHASHSEED=0 python3.14 -P -s -B`, as T506's plan states, because `-I` ignores the variable the script asserts.

## Files

| Replayed | Against `results/t506/` | Result |
|---|---|---|
| 22 `*.lines.jsonl` (10 T467, 10 narrowing, 2 Timm) | same names | 22 of 22 byte-identical; `replay/texts.sha256` |
| `replay/t506/t506.json` | `t506.json` | byte-identical, 419 of 419 values equal |
| `replay/t506.log` | `t506.log` | byte-identical |
| `replay/t506/t506.md` | `t506.md` | identical up to the hand-added "Graph:" and "Reading" text |
| `replay/t506/quire_types.svg` | `quire_types.svg` | one line differs: the host footnote (M5 32 GB, macOS 27.0.1 before; M5 Pro 48 GB, macOS 27.2.1 now) |

## Numbers quoted in F577 and the "Reading" text
| Source | Quantity | Old | Replay | Same |
|---|---|---|---|---|
| F577 | Voynich A types, first to last quire | 543-509 | 543-509 | yes |
| F577 | T467 types | 591-595 | 591-595 | yes |
| F577 | T498 types | 589-885 | 589-885 | yes |
| F577 | T503 types | 590-487 | 590-487 | yes |
| F577 | narrowing control types | 588-403 | 588-403 | yes |
| F577 | T503 rho, A | -0.83 | -0.83 | yes |
| F577 | T503 seeds with a significant fall | 3 of 5 | 3 of 5 | yes |
| F577 | Voynich A rho | +0.09 | +0.09 | yes |
| F577 | T467 seeds that fall | 0 of 5 | 0 of 5 | yes |
| F577 | narrowing control seeds that fall (control passes) | 5 of 5 | 5 of 5 | yes |
| F577 | fall trait: T503 misses | 3 of 5 | 3 of 5 | yes |
| F577 | new-share trait: T503 misses | 0 of 5 | 0 of 5 | yes |
| F577 | traits that join the scorecard | 0 | 0 | yes |
| F577 | A quires of 1,000 tokens or more | 6 | 6 | yes |
| F577 | B quires of 1,000 tokens or more | 3 | 3 | yes |
| t506.md Reading | T503 new share, lowest-highest seed | 0.618-0.652 | 0.618-0.652 | yes |
| t506.md Reading | lowest T467 new share | 0.678 | 0.678 | yes |
| t506.md Reading | Voynich A new share | 0.695 | 0.695 | yes |
| t506.md Reading | T467 new share, median | 0.695 | 0.695 | yes |

## Every number in the replayed tables

These are the replayed `t506.md`, identical to the old file.

### Replay: Controls (A)

- Fall: narrowing sheet falls in 5 of 5 seeds, T467 in 0 of 5: pass
- New share: narrowing sheet 0.647 0.536 0.591 0.639 0.612, T467 lowest 0.678: pass

### Replay: Layout A (medians over seeds)

| Text | Types per quire, first 1,000 tokens | Rho | Seeds that fall | New share | New share matches | Whole-quire new share |
|---|---|---:|---:|---:|---:|---:|
| Voynich | 543 469 504 555 535 509 | 0.086 | 0 of 1 | 0.695 | - | 0.704 |
| Timm | 352 375 364 430 423 | 0.800 | 0 of 1 | 0.704 | 1 of 1 | 0.681 |
| T467, no drift | 591 560 582 592 585 595 | 0.543 | 0 of 5 | 0.695 | 5 of 5 | 0.700 |
| T498 r 0.1 | 589 650 702 831 866 885 | 1.000 | 0 of 5 | 0.834 | 5 of 5 | 0.842 |
| T503 r 0.2 | 590 588 595 536 495 487 | -0.829 | 3 of 5 | 0.640 | 5 of 5 | 0.626 |
| Narrowing control | 588 566 534 453 452 403 | -1.000 | 5 of 5 | 0.612 | 5 of 5 | 0.607 |

### Replay: Layout B (medians over seeds)

| Text | Types per quire, first 1,000 tokens | Rho | Seeds that fall | New share | New share matches | Whole-quire new share |
|---|---|---:|---:|---:|---:|---:|
| Voynich | 383 519 441 | 0.500 | abstain | 0.741 | - | 0.732 |
| Timm | 395 | - | abstain | - | 0 of 1 | 0.626 |
| T467, no drift | 580 580 579 | 0.500 | abstain | 0.689 | 5 of 5 | 0.707 |
| T498 r 0.1 | 797 809 858 | 1.000 | abstain | 0.861 | 5 of 5 | 0.815 |
| T503 r 0.2 | 575 574 578 | -0.500 | abstain | 0.592 | 5 of 5 | 0.658 |
| Narrowing control | 504 486 440 | -1.000 | abstain | 0.542 | 2 of 5 | 0.618 |

### Replay: Inclusion rule (A)

| Trait | Control | T503 misses | T467 matches | Joins |
|---|---|---:|---:|---|
| Fall | pass | 3 of 5 | 5 of 5 | no |
| New share | pass | 0 of 5 | 5 of 5 | no |

## Graph values

Distinct words in the first 1,000 tokens of each quire, A layout (`replay/t506/quire_types.svg`).

| Text | Quire 1 | Quire 2 | Quire 3 | Quire 4 | Quire 5 | Quire 6 |
|---|---:|---:|---:|---:|---:|---:|
| Voynich A | 543 | 469 | 504 | 555 | 535 | 509 |
| common-part revisions (T503) | 590 | 588 | 595 | 536 | 495 | 487 |
| no drift (T467) | 591 | 560 | 582 | 592 | 585 | 595 |
| uniform revisions (T498) | 589 | 650 | 702 | 831 | 866 | 885 |
| Timm | 352 | 375 | 364 | 430 | 423 | - |
| narrowing control | 588 | 566 | 534 | 453 | 452 | 403 |
