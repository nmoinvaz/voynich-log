# T966: does a two-pass letter scramble add a trait one pass does not?

**Supported by the filed rule, but barely.** Sort then swap and sort then disk match one trait, types
with a one-edit neighbor, that neither of their own passes nor plain text matches. One uniform key per
line, a single pass, matches it better, and at a 26% match band instead of 25% both new traits vanish.

## The new trait

Median share of repeated word types with a one-edit neighbor, and seeds of 10 inside the band. The
Voynich has 99.9% (A) and 99.7% (B), so the band starts near 74.9%.

| Arm | Latin A | Latin B | Italian A | Italian B | German A | German B | Bibles met |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain | 58.6 (0) | 58.2 (0) | 57.7 (0) | 58.9 (0) | 64.8 (0) | 71.3 (0) | 0 |
| line sort | 78.1 (10) | 74.8 (5) | 75.5 (7) | 68.4 (0) | 81.9 (10) | 79.1 (10) | 1 |
| page swap | 72.0 (0) | 72.4 (0) | 73.7 (3) | 76.5 (9) | 79.9 (10) | 83.1 (10) | 1 |
| page disk | 56.9 (0) | 55.1 (0) | 57.4 (0) | 58.0 (0) | 64.9 (0) | 72.6 (0) | 0 |
| **sort+swap** | 80.9 (10) | 83.5 (10) | 82.4 (10) | 81.6 (10) | 89.1 (10) | 88.7 (10) | 3 |
| **sort+disk** | 76.3 (9) | 76.5 (10) | 75.5 (7) | 72.0 (0) | 85.0 (10) | 81.0 (10) | 2 |
| line full | 89.8 (10) | 92.7 (10) | 91.6 (10) | 89.6 (10) | 91.4 (10) | 90.8 (10) | 3 |

Timm's text reads 97.3 in both layouts.

## How firm it is

- Line sort fails Latin B with 5 of 10 seeds inside the band. Its median, .7484, sits on the band
  edge, .7479.
- With the band at 26%, line sort meets the trait and no arm has a new one. At 24%, only sort+swap
  does. This check was made after the results.
- No two-pass arm misses fewer core traits than plain text in both layouts.

## Gate

Committed before any scrambled arm was scored (13f683f8). All checks pass.

| Check | Result |
|---|---|
| fixed key identical to plain on all 13 | 60 of 60 |
| full line key plus page key is the composed line key | 120 of 120 |
| line turn then page sort is page sort | 60 of 60 |
| layout traits equal to plain | 900 of 900 |
| Timm calls a new trait against plain | `oneedit` |
| fixed key calls no new trait | none |

## All arms

Traits met on 2 of 3 Bibles in both layouts. Core misses, end lock and h2 are medians, A / B.

| Arm | Traits met | Core missed (of 9) | End lock | h2 |
|---|---|---:|---:|---:|
| plain | drift, fill | 6 / 7 | .36 / .36 | 3.15 / 3.15 |
| line disk | reset, halves, fill | 6 / 5.5 | .31 / .31 | 3.91 / 3.93 |
| line sort | fill | 7 / 7 | .26 / .26 | 3.82 / 3.85 |
| line turn | halves, types, fill | 6 / 6 | .26 / .26 | 3.47 / 3.49 |
| line full | oneedit, fill | 8 / 8 | .26 / .26 | 4.57 / 4.59 |
| page swap | drift, fill | 7 / 7 | .36 / .36 | 4.15 / 4.04 |
| page disk | halves, fill | 6 / 7.5 | .34 / .35 | 3.90 / 3.89 |
| page sort | fill | 9 / 8 | .40 / .49 | 3.80 / 3.82 |
| fixed sort | drift, fill | 8 / 7 | .57 / .56 | 2.59 / 2.57 |
| disk+swap | drift, fill | 6 / 7 | .31 / .30 | 4.45 / 4.40 |
| disk+disk | fill | 8 / 8 | .29 / .30 | 4.34 / 4.36 |
| disk+sort | fill | 8 / 9 | .39 / .47 | 4.17 / 4.17 |
| sort+swap | oneedit, drift, fill | 7 / 6 | .26 / .26 | 4.25 / 4.22 |
| sort+disk | oneedit, fill | 8 / 8 | .26 / .26 | 4.18 / 4.18 |
| turn+swap | drift, fill | 7 / 7 | .26 / .26 | 4.25 / 4.17 |
| turn+disk | fill | 9 / 9 | .26 / .26 | 4.07 / 4.08 |
| Timm | oneedit, fill | 7 / 4 | .71 / .71 | 2.17 / 2.18 |

`exclusive_cells.csv` lists 10 cells a two-pass arm matches and its passes and plain do not: 3 of
`oneedit` and 7 of word-pair information. They do not enter the verdict once a new trait exists.

## Limits

- Refers to these pass types and three Bibles only.
- Letter scrambles keep word lengths, so the three layout traits are plain text's.
- The drift step differs from the one behind the published Voynich values (see `plan.md`). Only their
  yes or no is used. Under a per-line key 99 to 100% of page pairs tie, so drift says little there.

## Files and run

`plan.md`, `gate.csv`, `gate_checks.csv`, `arms.csv`, `cells.csv`, `new_traits.csv`,
`exclusive_cells.csv`, `summary.csv`, `verdict.txt`. `scripts/t966_scramble.py` in modes `gate`,
`arms` and `report` (commands in `plan.md`); all exit 0. A second full run, with its own random hash
seed, gave the same bytes in all 8 output files.
