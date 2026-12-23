# T1173 · Replay of T728

**Supported.** T728's `control.md` and `tables.md` are byte-identical on replay, so every
logged estimate reproduces (967 table cells, [compare.csv](compare.csv)).
The replay was full ([plan](plan.md)).

F819's text rounds two B figures wrongly, each from T728's already rounded README:

| F819 says | Replayed | Correct one-decimal figure | T728 README |
|---|---|---|---|
| +14.2 points | 14.1470 | +14.1 | +14.15 |
| +7.1 to +21.3 | 7.0465 to 21.3231 | +7.0 to +21.3 | +7.05 to +21.32 |

The interval stays above zero, so the weak-cuts decision does not change. The F819 text is at
`findings.csv:820`. The replayed values are at `replay/tables.md:31`, the same line as
`results/t728/tables.md:31`. The other numbers in T728's plan and README (seeds, draws, percentiles,
the f34r.5 gap) are settings of the unchanged code.

![Replayed intervals](replay/t728.svg)

## Files

| File | `results/t728/` against `replay/` | Logged sha256 (16) | Replayed sha256 (16) |
|---|---|---|---|
| control.md | identical | 1aba7798c9684df9 | 1aba7798c9684df9 |
| tables.md | identical | 673cd5002b69abe3 | 673cd5002b69abe3 |
| t728.svg | differs in the footnote's host line only | f8a73ced8eae43d0 | 6fe9920c2a398acd |

## Quoted numbers

Replayed values show two more digits than the quoted text.

| Source | Quantity | Logged | Replayed | Match |
|---|---|---|---|---|
| README | B contrast, prose | 14.15 percentage points | 14.1470 | yes |
| README | B 1:3 gaps | 115/130 (88.46%) | 115 / 130 / 88.4615 | yes |
| README | B 1:2 gaps | 515/693 (74.31%) | 515 / 693 / 74.3146 | yes |
| README | B all gaps | 820/6,923 (11.84%) | 820 / 6923 / 11.8446 | yes |
| README | B 1:3 minus 1:2, points | +14.15 (+7.05 to +21.32) | 14.1470 / 7.0465 / 21.3231 | yes |
| README | A 1:3 gaps | 16/20 (80.00%) | 16 / 20 / 80.0000 | yes |
| README | A 1:2 gaps | 143/192 (74.48%) | 143 / 192 / 74.4792 | yes |
| README | A all gaps | 258/2,395 (10.77%) | 258 / 2395 / 10.7724 | yes |
| README | A 1:3 minus 1:2, points | +5.52 (-27.08 to +29.21) | 5.5208 / -27.0806 / 29.2085 | yes |
| README | B paired change, thirds | -0.0131 (-0.0213 to -0.0056) | -0.013066 / -0.021288 / -0.005611 | yes |
| README | B GC-ZL, restored none | +0.0169 (+0.0084 to +0.0282) | 0.016892 / 0.008355 / 0.028173 | yes |
| README | A GC-ZL, restored none | -0.0072 (-0.0357 to +0.0281) | -0.007245 / -0.035694 / 0.028054 | yes |
| README | B GC-ZL, restored thirds | +0.0038 (-0.0006 to +0.0107) | 0.003826 / -0.000648 / 0.010740 | yes |
| README | A GC-ZL, restored thirds | -0.0161 (-0.0443 to +0.0179) | -0.016147 / -0.044257 / 0.017888 | yes |
| README | B GC-ZL, restored remaining | +0.0160 (+0.0080 to +0.0255) | 0.016022 / 0.007954 / 0.025508 | yes |
| README | A GC-ZL, restored remaining | -0.0032 (-0.0312 to +0.0337) | -0.003218 / -0.031150 / 0.033707 | yes |
| README | B IT classes | B, 1, 18, 36, 2, 8, 0 | 1 / 18 / 36 / 2 / 8 / 0 | yes |
| README | A IT classes | A, 0, 0, 6, 0, 4, 0 | 0 / 0 / 6 / 0 / 4 / 0 | yes |
| F819 | B 1:3 share | 88% | 88.46 | yes |
| F819 | B 1:2 share | 74% | 74.31 | yes |
| F819 | B all-space share | 12% | 11.84 | yes |
| F819 | B contrast point | +14.2 points | 14.147 | no, text rounding |
| F819 | B contrast interval | +7.1 to +21.3 | 7.047 / 21.323 | no, text rounding |
| F819 | B GC-ZL, thirds restored | +.004 (-.001 to +.011) | 0.00383 / -0.00065 / 0.01074 | yes |
| F819 | B 1:3 and 1:2 counts | B 115/130 against 515/693 | 115 / 130 / 515 / 693 | yes |
| F819 | B all gaps | 820/6,923 | 820 / 6923 | yes |
| F819 | A 1:3 and 1:2 counts | A 16/20 against 143/192 | 16 / 20 / 143 / 192 | yes |
| F819 | A contrast, points | +5.5, -27.1 to +29.2 | 5.521 / -27.081 / 29.208 | yes |
| F819 | B paired change | -.013 (-.021 to -.006) | -0.01307 / -0.02129 / -0.00561 | yes |
| F819 | B other complex alone | +.016 | 0.01602 | yes |
| T728 row | B 1:3 of complex spans | 65 of 68 | 65 / 68 | yes |

## Other claims

| Claim | Holds |
|---|---|
| Weak cuts: B contrast interval above zero | yes |
| A interval includes zero | yes |
| Other complex divisions alone leave B positive | yes |
| Every 1:3 ZL word type occurs once | yes |
| Only matching IT division is chey·qy·taiin in B | yes |
| IT2a matches GC's three-way division once in B (F819) | yes |
| No drawing breaks among the GC separators | yes |
| Every draw had both denominators | yes |
| GC paragraph commas 2242 | yes |
| A fresh process reproduces tables and controls | yes |
| Each deliberate error exits nonzero | yes |

## Table cells

| File | Table | Cells | Differing |
|---|---|---:|---:|
| control.md | Complex restoration | 10 | 0 |
| tables.md | Ending contrasts | 48 | 0 |
| tables.md | GC separators | 56 | 0 |
| tables.md | Uncertainty contrasts | 12 | 0 |
| tables.md | IT on the same occurrences | 16 | 0 |
| tables.md | Word inventory | 825 | 0 |

## Commands and exit codes

`scripts/t1173_run.sh` ran the [planned commands](plan.md). Times are wall seconds.

| Step | Exit | Seconds |
|---|---:|---:|
| control | 0 | 24 |
| tables | 0 | 36 |
| control-again | 0 | 24 |
| tables-again | 0 | 34 |
| mutate-edit | 1 | 0 |
| mutate-comma | 1 | 0 |
| mutate-it | 1 | 1 |
| mutate-page | 1 | 0 |
| mutate-edge | 1 | 0 |
| graph | 0 | 0 |

Then, with the same interpreter, arguments and `nice -n 10`:

```sh
python -I -B scripts/t1173_unrounded.py $A > replay/unrounded.md 2> replay/unrounded-contrast.txt  # exit 0
python3.14 -I -B scripts/t1173_compare.py                                                          # exit 0
```

`t1173_unrounded.py` was added after the plan. It prints the same report at full precision,
to settle the roundings. `t1173_graph.py` is the only patched copy: its folder is
`results/t1173/replay`. No old script was changed, and no solver was called.

The import chain loads `t156_161.py`. T728 reports no drift rho or p.
