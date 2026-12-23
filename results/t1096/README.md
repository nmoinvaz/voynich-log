# T1096 · Replay of T679

**Supported.** T679's script, rerun with its own seeds on the current data,
wrote a `tables.md` byte-identical to the committed one (sha256
`e4b7069fd25d07f64f75f0fd64b12e2dec971abfd9d5ede2753f4463fa31d810`). All 57
checks of the numbers in T679's README and the F763 row match. The full run
was replayed, not a subset.

[Plan](plan.md) · [Replayed tables](replay/tables.md) · [Compared numbers](compare.md)

## Commands

Run from the worktree root (origin/main 99be9b73 plus the plan commit).
Python 3.14.7, numpy 2.5.5, one process at nice -n 10.

| Command | Exit | Result |
|---|---:|---|
| `py scripts/t1096_t679_pairs.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl > results/t1096/replay/tables.md` | 0 | full run, 65 s |
| `cmp results/t679/tables.md results/t1096/replay/tables.md` | 0 | identical |
| same script with `--mutate=plant` | 1 | stopped, "plant endpoints differ" |
| same script with `--mutate=expected` | 1 | stopped, "expected count fixture failed" |
| same script with `--mutate=rank` | 1 | stopped, "top-ten fixture failed" |
| `py scripts/t1096_compare.py > results/t1096/compare.md` | 0 | 0 mismatches |

`py` is `nice -n 10 uv run -q --no-project --with numpy python -I -B`.

Copies and additions under `scripts/`

- `t1096_t679_pairs.py` is `t679_pairs.py` with one line changed by sed.
  `ROOT` points to `results/t1096/replay`, so the temporary GC2a rendering
  stays out of the old results folder.
- `t1096_compare.py` is new. It checks the README and F763 numbers against the
  replayed tables.

Home paths in the three `replay/mutate_*.err` tracebacks are written as `~`.

## Not covered

- F763's note that the 20% plant was replaced before any count is history that
  a rerun cannot show. The rerun does show that ZL has 124 o→q pairs for a
  target of 125.
- The later checks cited in the F763 row (T822, F913) were not replayed.
- The replay shows that the code and data give these numbers again. It is not
  an independent implementation.

## Compared numbers

| Source | Number | Logged | Replayed | Match |
|---|---|---|---|---|
| README raw | ZL3b unique pairs | 594 | 594 | yes |
| README raw | ZL3b top ten / total | 26 / 624 | 26 / 624 | yes |
| README raw | ZL3b share | 4.167% | 4.167% | yes |
| README raw | ZL3b central 95% | 3.365–4.808% | 3.365–4.808% | yes |
| README raw | ZL3b upper tail | 0.364864 | 0.364864 | yes |
| README raw | IT2a unique pairs | 599 | 599 | yes |
| README raw | IT2a top ten / total | 25 / 626 | 25 / 626 | yes |
| README raw | IT2a share | 3.994% | 3.994% | yes |
| README raw | IT2a central 95% | 3.195–4.473% | 3.195–4.473% | yes |
| README raw | IT2a upper tail | 0.341066 | 0.341066 | yes |
| README raw | GC2a unique pairs | 567 | 567 | yes |
| README raw | GC2a top ten / total | 30 / 601 | 30 / 601 | yes |
| README raw | GC2a share | 4.992% | 4.992% | yes |
| README raw | GC2a central 95% | 3.494–4.992% | 3.494–4.992% | yes |
| README raw | GC2a upper tail | 0.030997 | 0.030997 | yes |
| README excess | ZL3b positive types | 591 | 591 | yes |
| README excess | ZL3b top ten / mass | 20.3812 / 569.2515 | 20.3812 / 569.2515 | yes |
| README excess | ZL3b share | 3.580% | 3.580% | yes |
| README excess | ZL3b 99th percentile | 4.171% | 4.171% | yes |
| README excess | ZL3b upper tail | 0.260074 | 0.260074 | yes |
| README excess | IT2a positive types | 596 | 596 | yes |
| README excess | IT2a top ten / mass | 19.8392 / 573.3303 | 19.8392 / 573.3303 | yes |
| README excess | IT2a share | 3.460% | 3.460% | yes |
| README excess | IT2a 99th percentile | 4.031% | 4.031% | yes |
| README excess | IT2a upper tail | 0.290971 | 0.290971 | yes |
| README excess | GC2a positive types | 565 | 565 | yes |
| README excess | GC2a top ten / mass | 24.3688 / 545.1047 | 24.3688 / 545.1047 | yes |
| README excess | GC2a share | 4.471% | 4.471% | yes |
| README excess | GC2a 99th percentile | 4.326% | 4.326% | yes |
| README excess | GC2a upper tail | 0.003900 | 0.003900 | yes |
| README controls | ZL3b clean formula calls | 0 / 20 | 0 / 20 | yes |
| README controls | ZL3b 60% formula calls | 20 / 20 | 20 / 20 | yes |
| README controls | ZL3b single-pair target | 125 | 125 | yes |
| README controls | ZL3b largest class count | 124 | 124 | yes |
| README controls | ZL3b single-pair calls | Infeasible | Infeasible | yes |
| README controls | IT2a clean formula calls | 0 / 20 | 0 / 20 | yes |
| README controls | IT2a 60% formula calls | 20 / 20 | 20 / 20 | yes |
| README controls | IT2a single-pair target | 125 | 125 | yes |
| README controls | IT2a largest class count | 129 | 129 | yes |
| README controls | IT2a single-pair calls | 0 / 20 | 0 / 20 | yes |
| README controls | GC2a clean formula calls | 0 / 20 | 0 / 20 | yes |
| README controls | GC2a 60% formula calls | 20 / 20 | 20 / 20 | yes |
| README controls | GC2a single-pair target | 120 | 120 | yes |
| README controls | GC2a largest class count | 121 | 121 | yes |
| README controls | GC2a single-pair calls | 0 / 20 | 0 / 20 | yes |
| F763 | 26 of the 624 | in row | same | yes |
| F763 | (4.2%, inside the 3.4-4.8% | in row | same | yes |
| F763 | p .36) | in row | same | yes |
| F763 | daiin above qokaiin, occurs five times | in row | same | yes |
| F763 | IT2a agrees (4.0%, p .34) | in row | same | yes |
| F763 | 594 different word pairs among 624 | in row | same | yes |
| F763 | positive-excess share 3.6% (99th percentile 4.2%) | in row | same | yes |
| F763 | GC2a raw share 5.0% (p .031) | in row | same | yes |
| F763 | positive-excess share 4.5% (p .004) | in row | same | yes |
| F763 | plant found as formula, all readings | 20/20 x3 | 20/20 x3 | yes |
| F763 | unplanted false calls | 0/20 x3 | 0/20 x3 | yes |
| F763 | single 20% plant infeasible in ZL | infeasible | infeasible | yes |

57 checks, 0 mismatches.
