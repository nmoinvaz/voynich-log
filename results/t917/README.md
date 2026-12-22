# T917 · Can set order redirect seeded draws?

**Refuted in this census.** No primary sampler receives an unsorted
enumeration of strings from a set or a set-derived mapping. There was
no eligible traversal to reverse on manuscript data. This answers a
specific source-order question. It does not establish full reproducibility
across Python or library versions.

| Scope | Count |
|---|---:|
| Tasks T660 through T712 | 53 |
| Titles with line or paragraph | 27 |
| Excluded among matches | 13 |
| Primary producer and reading units | 14 |
| Explicitly sorted before assignment | 5 |
| First occurrence or other ordered input | 9 |
| Exposed or unresolved | 0 |

The [inventory](inventory.csv) gives each source path, its ordering argument
and all exclusions. Each eligible study has a ZL primary unit. T681 uses
ZL against GC. GC also contributes to T661 and T711 through the same
sampling routines. IT2a is secondary in this frame. T697 and T704 have
explicit rules despite their exploratory status. T685 uses exact tails and
draws only in its gate.

## Why order is fixed

| Producers | Population receiving the draws |
|---|---|
| T661 | Each paragraph retains its place. The sampler sorts the possible successors and its queues. The set of allowed links tests membership. |
| T702, T705, T707, T708 | The page or stratum keys are sorted. Within strata the producer appends observations in line order or explicitly sorts the margins. |
| T667, T688, T697, T704 | T663 assigns page numbers at first occurrence in the filtered line stream. The page sets used in reporting supply counts only. |
| T672, T700 | The bootstrap receives one accumulator or matrix per page in first encounter order. |
| T678 | Position lists follow the first token for each head. Its page bootstrap separately sorts the keys. |
| T681, T711 | The former follows matched ZL lines. The latter builds page margins by first encounter. The set of separator offsets is used only for lookup. |

All strings can retain exactly the same frequencies while the units drawn
change. In the [toy](gate.csv), reversing the four tied observations changes
the selected value from zero to one. Sorting them first restores zero. The
dropped observation has value zero, so checking the total alone would miss it.
The multiset check rejects it.

The [plan](plan.md), source inventory and gate were frozen at 5c269fe1.
[Source fingerprints](sources.csv) include line indexes of set expressions
and random draws. Those indexes help locate relevant code. The classification
comes from tracing the listed paths by hand, including upstream group order.
No primary comparison required a new tail, interval or verdict. No published
score or control was changed.

## Replay

From the worktree root, verify the frozen source fingerprints, ledger inventory
and synthetic draws byte for byte. The second command must fail on the missing
unit. The commands read local source and ledger files only.

```sh
nice -n 10 python3 -I -B scripts/t917_gate.py --verify
nice -n 10 python3 -I -B scripts/t917_gate.py --mutate=drop
```
