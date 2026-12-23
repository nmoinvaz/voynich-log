supported

# T1216: replay of T743

Every number in results/t743 and in findings row F847 reproduces. The replay was full, with no subset.

## Files against results/t743

| File | Result |
|---|---|
| units.json, units.md, calls.json, t743.md, notes.md | byte-identical (notes.md is a copied input) |
| 12 run_t*.json, 12 task_t*.log | byte-identical |
| fixture.log, hand2.log, regate.log | byte-identical |
| t743.svg | differs on line 177 only: the footnote names the host (old `Apple M5 Pro, 48 GB, macOS 27.2.1`, replay `Apple M5, 32 GB, macOS 27.0.1`) |
| exits.txt | same 15 phases, all exit 0; clock times differ (the replay writes done.*.txt files) |
| plan.md | hand-written, not replayed |

`replay/regate/regate.json` is also byte-identical to results/t739/regate.json. No replayed file is over 100 kB.

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| units | 104 | 104 | yes |
| logged excess, stand | 65 | 65 | yes |
| logged null | 18 | 18 | yes |
| null keeping 80% | 6 | 6 | yes |
| null weak | 12 | 12 | yes |
| not read, weak | 21 | 21 | yes |
| weak null by finding | {F788: 1, F800: 3, F821: 2, F825: 2, F840: 4} | {F788: 1, F800: 3, F821: 2, F825: 2, F840: 4} | yes |
| F788 ZL3b cross-break % | 53.5 | 53.5 | yes |
| F800 quire F ZL3b % | 46.5 | 46.5 | yes |
| F800 quire F IT2a % | 35.5 | 35.5 | yes |
| F800 quire A IT2a % | 79.5 | 79.5 | yes |
| hand 1 quires at 80%, ZL3b | [quire C] | [quire C] | yes |
| hand 1 quires at 80%, IT2a | [quire C] | [quire C] | yes |
| hand 1 quires predicted 80%, per reading | [2, 2] | [2, 2] | yes |
| F821 under line ZL3b % | 21 | 21 | yes |
| F821 under line IT2a % | 22.5 | 22.5 | yes |
| F825 ZL3b % | 64 | 64 | yes |
| F825 IT2a % | 62 | 62 | yes |
| F814 IT2a line n, of 200 | 160 | 160 | yes |
| completed: F821 ZL3b, IT2a; F840 ZL3b line n | [66, 67, 17] | [66, 67, 17] | yes |
| predicted %: same three | [92, 89, 83] | [92, 89, 83] | yes |
| standard error near 80%, points | 3 | 3 | yes |
| F788 ZL3b cross-break p | .16 | .1615 | yes |
| mutation `--mutate=down` fails the fixtures | yes | yes (exit 1, "plants must only go up") | yes |

t743.md is rebuilt from the hand-written notes.md, so its prose numbers are checked by the rows above, not by the file match.

## Wording gap

findings.csv:848 (F847), findings.csv:801 (F800) and results/t743/t743.md:24 say only quire C is testable in either
reading. This holds for hand 1's quires, which T712's drift rule uses. Quire M (hand 2) also passes, with 200 of 200 in
both readings (t743.md unit table). No verdict changes. No rounding differences were found.

## Commands

| Command | Exit |
|---|---|
| `scripts/t1216_run.sh /private/tmp/claude-501/t1216_tree` (first launch, stopped) | hand2, regate, t707 failed |
| `gtimeout 3600 scripts/t1216_run.sh /private/tmp/claude-501/t1216_tree2` | 0, every phase 0 |
| `python3 -I -B scripts/t1216_compare.py /private/tmp/claude-501/t1216_tree2` | 0 |
| `t743_gate.py ... fixture --mutate=down` from the scratch tree | 1, as expected |

The first launch failed because its scratch tree lacked results/t442 and other folders that imported modules read
(see plan.md). Phase times are in replay/steps.txt, about 10 minutes in all. Python 3.14 with numpy, one process,
nice 10. No script was edited. No solver.
