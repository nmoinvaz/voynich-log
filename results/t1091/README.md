# T1091 · replay of T637

**supported.** The replayed report is byte-identical to `results/t637/t637.md`.

Scope: all of T637, no subset. Script unchanged from origin/main at dcc0334b, research data
at 816e49d8, NumPy only, one process at nice -n 10 with OMP_NUM_THREADS=1. Plan: [plan.md](plan.md).

sha256 of both reports: `db38aae6e4d7305933aaf2524b777a1def3edaada09cb226482a3253e344d15d`.

## Numbers

All 'replayed' values come from [replay/t637.md](replay/t637.md). The derived ones are
recomputed by `scripts/t1091_check.py` into [replay/check.txt](replay/check.txt).

| Number (F715 and results/t637) | Logged | Replayed | Match |
|---|---|---|---|
| Comparisons passed | 12 of 12 | 12 of 12 | yes |
| On the same side of the expectation as ZL | 12 of 12 | 12 of 12 | yes |
| Largest relative difference from ZL | 6.73% (t, A later) | +6.73% (t, A later) | yes |
| MI z, unequal openings, A / B | 7.0 / 12.7 | 7.015 / 12.695 | yes |
| Gallows observed / expected, A / B | 0.426 / 1.085 | 0.426 / 1.085 | yes |
| Directed ratios above 1.3, A / B | 9 / 9 of 10 | 9 / 9 of 10 | yes |
| Word identity with ZL (tokens) | .918 (19,719) | .918 (19,719) | yes |
| Word identity with IT2a (tokens) | .914 (18,299) | .914 (18,299) | yes |
| Passed without unreadable openers | 12 of 12 | 12 of 12 | yes |
| ch, A later, without unreadable openers | -15.79% | -15.79% | yes |
| Lines lost, A / B | 1 / 2 | 1 / 2 | yes |
| Later word promoted, A / B | 39 / 29 | 39 / 29 | yes |
| ch openings from promotions, A | 16 / 82 | 16 / 82 | yes |
| ch openings from promotions, B | 6 / 62 | 6 / 62 | yes |

The script stops unless T442's token losses (685 of 36,663), T442's pooled table and T632's
published ZL and IT2a opening tables return. It exited 0.

## Commands

`ARGS` is `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

| Command | Exit | Note |
|---|---:|---|
| `scripts/t637_openings.py $ARGS > results/t1091/replay/t637.md` | 0 | 4 s |
| `... $ARGS --mutate=opening` | 1 | GC opening fixture failed, before any GC measurement |
| `... $ARGS --mutate=identity` | 1 | T442 identity mismatch for ZL, before any GC measurement |
| `... $ARGS --mutate=self` | 1 | short-page enumeration mismatch, before any GC measurement |
| `cmp results/t637/t637.md results/t1091/replay/t637.md` | 0 | identical |
| `scripts/t1091_check.py results/t1091/replay/t637.md` | 0 | derived numbers |

## Disagreements

None. The script writes its rendered GC text to a temporary directory under `results/t637/`
and removes it; no file there changed.

The replay shows that the logged numbers follow from the committed code and current data.
It is not an independent check of the method.
