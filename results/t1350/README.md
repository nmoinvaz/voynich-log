# T1350 · Recount of T665

**Supported.** 328 of 328 deciding values match and the call is Unusual. All 10 scored texts have
0 excess pairs. ZL3b has 10, of which 7 replicate in GC2a.

[Plan and tolerances](plan.md) · [All values](checks.csv) · [Unstated steps](unstated.csv) ·
[Blind counts](blind.csv) · [Recount](recount.json)

| Value | T665 | Recount |
|---|---:|---:|
| Blocks and lines, 21 texts | as printed | all equal |
| Powered pairs, 21 texts | as printed | all equal |
| Passing texts | 10 | 10, the same |
| Excess pairs in passing texts | 0 | 0 |
| ZL3b eligible, powered | 89, 51 | 89, 51 |
| ZL3b excess, deficits, displaced | 10, 4, 4 | 10, 4, 4 |
| Replicated in ZL3b and GC2a | 7 | 7 |
| Raw p < .05, passing texts | 3.0 to 7.6% | 3.0 to 7.6% |
| Raw p < .05, ZL3b | 30.3% | 30.3% |

Observed count, mean, p and call of every eligible pair match to the printed digits in the 10
passing texts and in ZL3b, GC2a and IT2a.

## Scope

- The blind pass (commit 54951266) used natural readings. It matched few units: the split filter,
  the Herne selection and the file-to-ID mapping are not in T665's plan.
- The final pass follows the loaders of T665, T652, T641 and T658 in new code that imports none
  of them. It reads T442's GC sign table.
- Block distributions use inclusion-exclusion, checked against brute force on 3,000 small blocks.
- Planted draws use my own sampler, so gate detections are replicates. Per pair they differ by at
  most 4 of 20, and no pair crosses 16.
- Not recounted: T652's admission of the 21 texts (list taken as given), its screen's byte match,
  T665's commit order and mutation runs.
- One comparison was corrected after first seeing results: H7's smallest p is printed `0.0190`
  and was compared as a string with `0.019`. It now compares numbers, as the plan's rounding rule
  says. No tolerance changed.
- The run used a Mac and python3.14, not the surface-laptop-4 and Python 3.10 the issue names.

## Runs

From the worktree root, `DL=~/Source/voynich-log/dl`, each with `nice -n 10 python3.14 -I -B`.

| Command | Exit |
|---|---:|
| `scripts/t1350_check.py` | 0 |
| `scripts/t1350_blindrun.py $DL results/t1350/blind.csv` | 0 |
| `scripts/t1350_recount.py $DL $PWD results/t1350/recount.json` (twice, byte-identical) | 0, 0 |
| `scripts/t1350_compare.py $PWD` (twice, identical checks.csv) | 0, 0 |
| `scripts/t1350_explore.py $DL` (exploratory) | 0 |

The blind scripts import `t1350_core.py`, whose block distribution was replaced during the blind
run (a recursion that ran out of memory on large blocks). `blind.csv` comes from the replacement.
Rerun with the final core, `blind.csv` is byte-identical.

## Text slips

- `results/t665/t665.md:98-99` says the split filter "looks at the end of the line above, not at
  its first letter". For F1, P1 and Herne it also tests the first word of the line below, in the
  joined-word and unattested-word rules (`scripts/t641_ordinary.py:50-62`).
