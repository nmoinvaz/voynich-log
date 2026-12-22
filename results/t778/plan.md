# T778 plan (issue #381, exploratory)

Written and committed before any gate and before any observed D. The count phase reads units and word counts only, no s values.

## Question

At line starts the rest of a `ch`/`sh` word is drawn as an ordinary word (T776, F868). If the stroke belongs to starting any run of
writing, the first word after a plant stem (a drawing gap `<->`) should show the same commoner rest. If it belongs to starting at the
margin, restarts should match mid-line words.

## Rule (the issue's, unchanged)

T776's statistic and gates, with the units changed. T776's rule text applies for everything not listed here
(`results/t776/plan.md`): leave-page-out f, strata prefix x length (2, 3, 4, 5, 6+) x f(chR) bin (0, 1, 2-4, 5-19, 20+), a stratum
counts with at least 2 restart and 5 mid-line units, D weighted by restart units, calls, gates, copies and plant draws.

* Readings: ZL3b-n primary, IT2a-n beside; GC2a marks no gaps and is left out. The overall call needs both readings, as in the issue's
  call rule: `start` (T776's "prefix") if both intervals lie above 0; `margin` (T776's "lexical") only if both hold 0 with the gates
  passed; else mixed; untestable if either reading fails a gate. The scripts print `prefix` and `lexical` for `start` and `margin`.
* Loader: T328 `lines`; gap flags are T328's (a `<->` before a word, with an earlier word on the line).
* Unit: the first readable word after a drawing gap inside a line (word index at least 1, gap flag set), first glyph `ch` or `sh`,
  nonempty rest R. A restart word that ends the line counts. A word between two gaps counts as a restart for its left gap.
* Pool: mid-line `ch`/`sh` words that are not first or last in the line and have no gap on either side.
* f(x): T379's mid-line counter (words 2 to n-1 of every line, gaps ignored) on other pages, as T776.
* Interval: 2,000 page bootstraps, `default_rng(778)`, A and B pooled, 20 copies per plant (`default_rng(778*1000 + i)` prefix plant,
  `778*1000 + 100 + i` lexical plant). Gates: (a) prefix plant called prefix at least 16 of 20; (b) lexical plant called lexical at
  least 16 of 20 and prefix at most 4. The gate reads no observed s.
* Stop rule: if a gate fails, report untestable with these counts and stop.
* Beside, labeled, run after the gates are committed: (1) the last word before a gap (same pool and statistic, `default_rng(788)`);
  (2) T776's line-start D on the pages that hold at least one restart unit (line starts with the paragraph start left out, same
  pool, `default_rng(788)`). Sections A and B per reading are post hoc.

## Code

`scripts/t778_restart.py` is `t776_prefix.py` with `corpus(L, kind, pages)` changed (kinds `restart`, `before`, `linestart`), the
synthetic corpora carrying their `ch`/`sh` stem restart at word 5 after a gap, and a `beside` phase. Fixture checks: leave-page-out
counts; restart, before and line-start units on a hand corpus; the gap-adjacent pool rule; strata keys; the D statistic against a
brute-force mean; calls and gate thresholds; synthetic prefix and lexical corpora called as built; both plants. Mutations lowgate,
nostrat, nolen, noleave, dflip, gateb, swapplant and adjacent each fail it (`fixture_--mutate=*.log`).

## Counts (no s values)

Restart units: ZL3b 181 (171 in included strata), IT2a 190 (181). Beside units: before a gap ZL3b 144 (132), IT2a 160 (147);
line starts on the same pages ZL3b 108 (99), IT2a 102 (89). T776 had 320 and 311 line-start units, so the units are enough for
the gate to be tried; the gate decides whether they are enough to call.

## Units, mid-line pool and strata with both classes (before any observed D)

| Reading | Section | Line-start units | Mid-line pool | Pages | Strata included | Line-start units in included strata |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | AB | 181 | 7160 | 196 | 26 | 171 |
| ZL3b | A | 147 | 2425 | 114 | 23 | 139 |
| ZL3b | B | 34 | 4735 | 82 | 8 | 26 |
| IT2a | AB | 190 | 7116 | 196 | 29 | 181 |
| IT2a | A | 161 | 2393 | 114 | 26 | 152 |
| IT2a | B | 29 | 4723 | 82 | 7 | 21 |

## Line-start / mid-line units per prefix, length and f(chR) bin, A+B pooled (before any observed D)

**ZL3b**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 3 | 0 / 5 | 0 / 3 | 2 / 19 | 14 / 202 |
| ch | 3 | 4 / 20 | 0 / 14 | 2 / 19 | 1 / 80 | 33 / 1346 |
| ch | 4 | 2 / 67 | 2 / 56 | 6 / 67 | 2 / 190 | 7 / 1240 |
| ch | 5 | 4 / 110 | 0 / 48 | 1 / 123 | 8 / 198 | 3 / 213 |
| ch | 6+ | 13 / 257 | 3 / 68 | 2 / 101 | 5 / 122 | 3 / 62 |
| sh | 2 | 0 / 2 | 0 / 4 | 1 / 2 | 0 / 5 | 15 / 170 |
| sh | 3 | 1 / 16 | 1 / 7 | 2 / 15 | 4 / 71 | 21 / 632 |
| sh | 4 | 3 / 41 | 0 / 23 | 0 / 42 | 1 / 101 | 7 / 779 |
| sh | 5 | 1 / 76 | 0 / 32 | 2 / 61 | 0 / 75 | 1 / 117 |
| sh | 6+ | 1 / 148 | 0 / 30 | 1 / 47 | 2 / 31 | 0 / 0 |

**IT2a**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 2 | 1 / 3 | 0 / 6 | 2 / 20 | 13 / 181 |
| ch | 3 | 3 / 23 | 1 / 9 | 2 / 16 | 3 / 92 | 32 / 1337 |
| ch | 4 | 2 / 78 | 3 / 44 | 5 / 59 | 2 / 182 | 13 / 1231 |
| ch | 5 | 5 / 118 | 0 / 53 | 3 / 122 | 7 / 201 | 2 / 198 |
| ch | 6+ | 13 / 261 | 3 / 66 | 2 / 94 | 7 / 117 | 4 / 54 |
| sh | 2 | 0 / 3 | 0 / 0 | 1 / 9 | 0 / 0 | 14 / 178 |
| sh | 3 | 0 / 11 | 1 / 11 | 1 / 14 | 3 / 67 | 21 / 641 |
| sh | 4 | 3 / 42 | 0 / 25 | 1 / 31 | 3 / 141 | 5 / 762 |
| sh | 5 | 2 / 72 | 0 / 38 | 1 / 50 | 0 / 77 | 1 / 118 |
| sh | 6+ | 2 / 146 | 0 / 34 | 1 / 42 | 2 / 37 | 0 / 0 |
