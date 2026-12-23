# T1178 · T745 reproduces on replay

**Supported.** T745's own scripts give the same numbers as T745 and F835.
`control.md` and `tables.md` are byte-identical. All 45 listed numbers
match. The whole task was replayed, with no subset.

[Plan](plan.md) · [Replayed gate](replay/control.md) · [Replayed tables](replay/tables.md) · [Replayed figure](replay/t745.svg) · [Faults](replay/mutations.txt)

## Files

| File | Numbers | Result |
| --- | ---: | --- |
| `control.md` | 150 | byte-identical, also to the gate as first committed at dd218998 |
| `tables.md` | 1,418 | byte-identical |
| `t745.svg` | | one line differs, the footnote that names the host |

The footnote reads "Apple M5, 32 GB, macOS 27.0.1" in T745 and "Apple M5
Pro, 48 GB, macOS 27.2.1" here. The plan marked it not decisive.

## Faults

Each stopped with exit 1, printed nothing and hit the check T745's README
names.

| Fault | Message |
| --- | --- |
| `gap` | atomic glyphs or broken chains |
| `rank` | rank check failed |
| `line` | line totals failed |
| `tail` | inclusive upper tail failed |
| `edge` | decision thresholds |

## Compared numbers

`scripts/t1178_compare.py` reads T745's README and F835 and looks each
number up in the replayed reports. The rows of `tables.md` and
`control.md` are covered by the byte comparison above.

| Source | Number | T745 | Replay | Match |
| --- | --- | --- | --- | --- |
| README | All pairs | 56 | 56 | yes |
| README | All Spearman | .927 | .927 | yes |
| README | All shuffle mean | .446 | .446 | yes |
| README | All middle 95% | [.229, .643] | [.229, .643] | yes |
| README | All upper p | .000100 | .000100 | yes |
| README | A pairs | 42 | 42 | yes |
| README | A Spearman | .874 | .874 | yes |
| README | A shuffle mean | .363 | .363 | yes |
| README | A middle 95% | [.089, .616] | [.089, .616] | yes |
| README | A upper p | .000100 | .000100 | yes |
| README | B pairs | 50 | 50 | yes |
| README | B Spearman | .900 | .900 | yes |
| README | B shuffle mean | .354 | .354 | yes |
| README | B middle 95% | [.093, .588] | [.093, .588] | yes |
| README | B upper p | .000100 | .000100 | yes |
| README | o → gallows ZL | 98/219 | 98/219 | yes |
| README | o → gallows GC2a | 141/299 | 141/299 | yes |
| README | y → gallows ZL | 175/1250 | 175/1250 | yes |
| README | y → gallows GC2a | 120/1234 | 120/1234 | yes |
| README | n → gallows ZL | 0/256 | 0/256 | yes |
| README | n → gallows GC2a | 1/262 | 1/262 | yes |
| README | o → a ZL | 26/47 | 26/47 | yes |
| README | o → a GC2a | 48/89 | 48/89 | yes |
| README | n → q ZL | 0/384 | 0/384 | yes |
| README | n → q GC2a | 0/379 | 0/379 | yes |
| F835 | glyph-class pairs | 56 | 56 | yes |
| F835 | Spearman | .927 | .927 | yes |
| F835 | shuffle range | .229-.643 | .229-.643 | yes |
| F835 | p | .0001 | .0001 | yes |
| F835 | A Spearman | .874 | .874 | yes |
| F835 | B Spearman | .900 | .900 | yes |
| F835 | shuffles at or above observed | 0 | 0 | yes |
| F835 | o → gallows ZL percent | 45 | 45 | yes |
| F835 | o → gallows GC2a percent | 47 | 47 | yes |
| F835 | o → gallows ZL | 98/219 | 98/219 | yes |
| F835 | o → gallows GC2a | 141/299 | 141/299 | yes |
| F835 | y → gallows ZL | 175/1250 | 175/1250 | yes |
| F835 | y → gallows GC2a | 120/1234 | 120/1234 | yes |
| F835 | n → gallows ZL | 0/256 | 0/256 | yes |
| F835 | n → gallows GC2a | 1/262 | 1/262 | yes |
| F835 | o → a ZL | 26/47 | 26/47 | yes |
| F835 | o → a GC2a | 48/89 | 48/89 | yes |
| F835 | n → q ZL | 0/384 | 0/384 | yes |
| F835 | n → q GC2a | 0/379 | 0/379 | yes |
| F835 | gate detections | 20/20 | 20/20 | yes |

After **n**, over all right classes, ZL doubts 93 of 4,947 gaps (1.9%) and
GC2a 27 of 5,006 (0.5%). This fits F835's "after n almost never".

## Note on F835's wording

F835 says the classes and gate were committed at a35ec795. That commit
holds the plan, with the classes and the gate rule. The gate's result,
`control.md`, was committed next at dd218998. Both come before the rates
at c0b9131d, so the finding stands.

## Commands

From the worktree root, with `run` as defined in [plan.md](plan.md).

| Command | Exit |
| --- | ---: |
| `run --control > results/t1178/replay/control.md` | 0 |
| `run > results/t1178/replay/tables.md` | 0 |
| `run --control --mutate=gap` (and `rank`, `line`, `tail`, `edge`) | 1 each, as intended |
| `nice -n 10 python3.14 -I -B scripts/t1178_graph.py` | 0 |
| `cmp results/t745/control.md results/t1178/replay/control.md` | 0 |
| `cmp results/t745/tables.md results/t1178/replay/tables.md` | 0 |
| `cmp results/t745/t745.svg results/t1178/replay/t745.svg` | 1, footnote only |
| `python3.14 -I -B scripts/t1178_compare.py` | 0 |

## Added scripts

- `scripts/t1178_time.py` times one planted trial for the plan.
- `scripts/t1178_graph.py` is T745's graph script with its folder changed.
- `scripts/t1178_compare.py` makes the table above.

No old script was changed. No replayed file exceeds 100 kB. No manuscript
text was decoded.
