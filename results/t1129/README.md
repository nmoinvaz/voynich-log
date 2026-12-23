## T1129: does T435 reproduce on a replay of its own scripts?

**Verdict: supported.** `scripts/t435_zodiac_room.py`, run unchanged with its own seed, wrote a `t435.md` byte-identical to
the committed one (sha256 `a5f952ae...0431`). Every F491 number the script produces matches.

One thing did not reproduce, outside the script's scope: F491's text-use count for `ar`. See below.

The full replay ran; no subset. One process, 20.6 s.

### Commands

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t435_zodiac_room.py ~/Source/voynich-research - - - results/t1129/replay/t435.md > results/t1129/replay/t435.log 2>&1` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1129_textuses.py ~/Source/voynich-research/voynich_20261028/data/ZL3b-n.txt results/t1129/replay/textuses.md` | 0 |
| `cmp results/t435/t435.md results/t1129/replay/t435.md` | 0 |

No path fix, worker limit or patched copy was needed.

### F491 against the replay

| Number | F491 | Replay |
|---|---|---|
| Room vs length, ZL / IT2a | .266 / .280 | +0.266 / +0.280 |
| Its p, both | .0002 | 0.0002 / 0.0002 |
| Room with order fixed, ZL / IT2a | .165 / .183 | +0.165 / +0.183 |
| Its p | .009 / .004 | 0.0092 / 0.0044 |
| Order with room fixed, ZL / IT2a | .133 / .108 | +0.133 / +0.108 |
| Its p | .03 / .07 | 0.0308 / 0.0666 |
| Readers' room vs length | .584 (.58), p .0001, 6 rings | +0.584, p 0.0001, 6 rings |
| ZL room vs length, same rings | .527 | +0.527 |
| Readers' room vs ZL room | .629 | +0.629 |
| Labels with 2+ words | 35 of 251 | 35 of 251 |
| Word count vs room | +.13, p .005 | +0.134, p 0.0052 |
| One-word labels, glyphs vs room | +.01 | +0.006 |
| First word in two-word vs one-word labels | 4.7 vs 5.8 | 4.69 vs 5.77 |
| Added words named | ar, am, al, dy, arar | ar 4, am 3, arar 2, al 2, dy 2 |

### Every number in results/t435/t435.md

86 numbers, by line of the file.

| Line | Row | T435 | Replay | Same |
|---:|---|---|---|---|
| 5 | ZL | 20, 258, +0.266, 0.0002, +0.133, 0.0308, +0.165, 0.0092 | 20, 258, +0.266, 0.0002, +0.133, 0.0308, +0.165, 0.0092 | yes |
| 6 | IT2a | 20, 258, +0.280, 0.0002, +0.108, 0.0666, +0.183, 0.0044 | 20, 258, +0.280, 0.0002, +0.108, 0.0666, +0.183, 0.0044 | yes |
| 12 | Length z | +0.50, +0.00, -0.51, -0.38, -0.50, +0.04, +0.01, +0.07, +0.74, +0.23, +0.08, -0.03 | +0.50, +0.00, -0.51, -0.38, -0.50, +0.04, +0.01, +0.07, +0.74, +0.23, +0.08, -0.03 | yes |
| 13 | Room (min) | 52, 59, 52, 49, 79, 51, 60, 59, 67, 60, 60, 57 | 52, 59, 52, 49, 79, 51, 60, 59, 67, 60, 60, 57 | yes |
| 14 | Labels | 20, 23, 24, 20, 25, 25, 22, 18, 19, 20, 20, 22 | 20, 23, 24, 20, 25, 25, 22, 18, 19, 20, 20, 22 | yes |
| 18 | Rings | 19, 10, 10, 10, 10, 10, 69 | 19, 10, 10, 10, 10, 10, 69 | yes |
| 22 | Length vs readers' room | +0.584, 0.0001 | +0.584, 0.0001 | yes |
| 23 | Length vs ZL room, same rings (cyclic) | +0.527 | +0.527 | yes |
| 24 | Readers' room vs ZL room | +0.629 | +0.629 | yes |
| 30 | words in the label | +0.134, 0.0052 | +0.134, 0.0052 | yes |
| 31 | first word's glyphs | +0.101, 0.0696 | +0.101, 0.0696 | yes |
| 32 | glyphs, one-word labels only (15 rings) | +0.006 | +0.006 | yes |
| 34 | Labels with 2+ words | 2, 35, 251, 4, 3, 2, 2, 2, 2, 1, 1 | 2, 35, 251, 4, 3, 2, 2, 2, 2, 1, 1 | yes |
| 38 | one word | 216, 5.77, 5.77 | 216, 5.77, 5.77 | yes |
| 39 | two words | 29, 4.69, 3.97, 8.66 | 29, 4.69, 3.97, 8.66 | yes |

### F491's text-use counts (not decisive, as declared in plan.md)

T435's script does not produce them, and no committed command does.

| Word | F491 | Paragraph loci | All loci but Lz | `P0` loci, tags as word breaks (post hoc) |
|---|---:|---:|---:|---:|
| ar | 316 | 324 | 380 | 312 |
| dy | 236 | 201 | 228 | 236 |
| al | 212 | 211 | 249 | 212 |

The two declared recounts match none of the three. A third rule, tried after seeing them, matches `dy` and `al` exactly and
gives 312 for `ar`. I found no rule that gives 316, so the cause is unknown: `findings.csv:492` says 316. The input data was
last changed on 2026-12-16, before T435. F491's point, that the added second word is a common short text word, holds at
either count.
