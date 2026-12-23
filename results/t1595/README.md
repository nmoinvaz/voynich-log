# T1595: re-audit of T802's gap-mark census

**Verdict: refuted.** T802's class holds for 32 of 33 findings. F829 differs, and F462's item list
is wrong on item 2. Code audit only: no score, gate or solver was run, and `findings.csv` is
untouched. Plan: [plan.md](plan.md). Census: [census.csv](census.csv). Comparison:
[checks.csv](checks.csv).

## Mismatches

**1. F829 has an IT2a arm on the gap quantity.** T802 and F904 list it among the findings that rest
on ZL's gaps alone, with "no IT2a arm on gaps". T739's `run_regate` also puts T736's IT2a groups
through the new gate. Those groups are cut at IT2a's own `<->` marks:

```
t739_gate.py:183-190
└─ t736_groups.py:90-92  reading_groups(dl, "IT2a")
   └─ t721_post.py:140-141  lines(dl/ivtff/IT2a-n.txt)
      └─ t328_gap_junction.py:20  "<->" sets the gap flag
```

The same run takes T732's IT2a words at ZL's positions (`t739_gate.py:183`). So the class is mixed.

This rests on a judgment. T739's plan calls these units "post hoc and beside". The 16 opener subsets
that decide its rule use no gap at all (`t739_gate.py:119-121`). This audit counts the post hoc
units because F829's own numbers report them: "all 18 units of T732 and T736 are untestable".
Leaving them out, the only other gap-dependent run is on ZL (`t739_gate.py:165`), and T802's class
would hold.

**2. F462's item 2 reads the gap as a space.** T802 says items 2, 4, 6 and 8 use IT2a's own marks.
Item 2 is a paragraph item:

```
t414_boot.py:186  "2": ("P", ...)
└─ t414_boot.py:224  paras_by_quire
   └─ t414_boot.py:41-43  T.zl_lines, swapped for lines_any by TL.use("IT2a")
      └─ t414_load.py:28  "<->" becomes "."; line 33 returns no gap field
```

The class of F462 stays mixed. The split over items 1 to 8 is:

| Gap handling | T802 | This audit |
|---|---|---|
| IT2a's own marks | 2, 4, 6, 8 | 4, 6, 8 |
| Read as a space | 1, 3, 5, 7 | 1, 2, 3, 5, 7 |

Item 9, which T802 does not list, also uses IT2a's own marks (`t414_boot.py:188`,
`t383_context.py:46-56`). Item 10 uses no gap flag. None of the items F462 names on IT2a (1, 2, 5, 7)
reads a gap.

## Classes

| Class | T802 | This audit | Findings in this audit |
|---|---:|---:|---|
| own | 23 | 23 | F337 F343 F350 F353 F382 F383 F389 F391 F434 F467 F496 F498 F507 F513 F514 F516 F518 F809 F824 F828 F840 F871 F876 |
| mixed | 1 | 2 | F462 F829 |
| zl-positions | 1 | 1 | F822 |
| none | 8 | 7 | F361 F454 F478 F790 F818 F833 F855 |
| total | 33 | 33 | |

Resting on ZL's gaps alone (zl-positions or none): 8 findings here, 9 in T802.

## First-gap check

Each producer's reader was run alone on `dl/ivtff/IT2a-n.txt` and compared with T793's literal
alignment ([readers.csv](readers.csv), [cases.csv](cases.csv)).

| Reader | Lines | With a gap | Equal | Differ by dropped tokens | Other differences |
|---|---:|---:|---:|---:|---:|
| `t328.lines` | 4023 | 626 | 608 | 18 | 0 |
| `t434.vlines` | 4117 | 636 | 636 | 0 | 0 |
| `t738.read` and `flags` | 4023 | 626 | 608 | 18 | 0 |
| `t763.parse` and `standard` | 4023 | 626 | 608 | 18 | 0 |
| `t779.read_none` | 94 | 10 | 10 | 0 | 0 |

The 18 lines are the ones where the reader drops an unreadable word before the gap. Every own and
mixed finding therefore reads `agree`. The `t328` and `t434` counts equal T802's, and the 18 loci
are the same set.

`t763.parse` with rare glyphs kept gives the same counts as without.

## Unstated steps

| Step the task leaves open | Choice made here |
|---|---|
| Which part of a finding needs an IT2a arm | The gap-dependent quantity, including post hoc runs in the producer whose result the finding reports |
| Runs added by later tasks | Not counted |
| A finding covering several items | Mixed when items differ; items listed |
| IT2a words cut at ZL's positions | Counted as resting on ZL's gaps, as the task says |
| Which alignment rows to compare | `scope=literal`, smallest IT2a word offset per locus |
| Lines the reader never returns | Not counted |
| Script not named by `tasks.csv` or `result_file` | A report under `results/tNNN/`, else the task-number file name ([history.csv](history.csv)) |

## Limits

* The census was not blind. F904 and several finding rows state T802's classes.
* Only the first gap of each line was checked.
* The brief limits what to read before the census. Beyond that list, the producers' `tasks.csv`
  rows, reports and saved outputs were read. Rows of `results/t793/inventory.csv` were also looked
  up, which was a slip. No class or script link rests on them.
* Read in earlier work: `t156_161`, `zl_lines`, `vx`, `t170_176`, `t162_169`, `t130_133`,
  `t184_192`, `t193_200`, `t082`, `t083`, `t201_205`, `t086_087`, `t252_joins`, `scorecard`, `mx`,
  `fold`, and the code of T419c, T717/T693/T667, T117-T122, T113-T116, T496, T042, T119, T236, T325,
  T830 and T378. None of the 26 producing tasks is among them. Some producers import code from that
  list: `vx`, `mx`, `scorecard`, `t130_133`, `t193_200`, `t325`, `t667` and `t693`.
* Only two producer scripts changed after their finding was logged: `t374_end_knows.py` and
  `t375_final_forms.py`, both in `da176f21`. Neither change touches the reader or the gap flag.
* The issue names Python 3.10 on surface-laptop-4. This ran with Python 3.14 on macOS.

## Commands

Run from the repository root. Each was run twice; the second run wrote to `<scratch>` and matched
byte for byte (`cmp` exit 0).

```
nice -n 10 python3.14 -I -B scripts/t1595_gaps.py ~/Source/voynich-log/dl results/t1595/readers.csv results/t1595/cases.csv   # exit 0
nice -n 10 python3.14 -I -B scripts/t1595_history.py results/t1595/history.csv   # exit 0
nice -n 10 python3.14 -I -B scripts/t1595_census.py results/t1595/readers.csv results/t1595/history.csv results/t1595/census.csv   # exit 0
nice -n 10 python3.14 -I -B scripts/t1595_compare.py results/t1595/checks.csv   # exit 0
```

## Text slips in T802's files

All paths are under `results/t802/`.

| File and line | Says | Source shows |
|---|---|---|
| `README.md:12,23,82`; `items.csv:13` | Item 2 reads IT2a's own marks | It reads a space (mismatch 2) |
| `README.md:23,82`; `items.csv:13` | T414's own-mark items are 2, 4, 6, 8 | Item 9 is one too |
| `README.md:50` | IT2a enters F829 only through T736's groups | T732's IT2a words enter as well (`t739_gate.py:183`) |
| `README.md:71,82,96`; `items.csv:2,13,27` | `t328_gap_junction.py:12-30` | `lines` ends at line 28 |
| `README.md:85-91`; `items.csv:16-22` | `t434_load.py:17-41` | `vlines` ends at line 38; `vlabels` starts at 41 |
| `README.md:95`; `items.csv:26` | `t732_transfer.py:140-153 mapped()` | `mapped` is at 95-118; 137 starts `subsets` |
| `README.md:97`; `items.csv:28` | `t738_gaps.py` `read(path)` is 55-72 | It runs to line 75 |

T802 also lists `t439c4_length_check.py` for F518, which this census does not. It uses the same
reader, so the class is unaffected.

The F829 row in `findings.csv` says "no IT2a arm read its own gaps", and F904 says the same. Both
follow T802 and were left as they are.
