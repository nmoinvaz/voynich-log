# T1320: independent recount of T194

## Verdict

**Refuted by the rule fixed in plan.md**: B's count of test lines is 383 in T194 and matches none of the
768 listed readings (386 under the primary one).

**This is a gap in the listed readings, not a numerical error in T194's run.** The issue says no T194
script survives. One does: `scripts/t193_200.py` lines 36-51. Read and run after the blind commit, it
reprints T194's table exactly, and an independent rebuild of its conventions passes 14 of 14 rows
(exploratory). Judged under that code's convention the result would be supported. plan.md was written on
the premise that no code survives, so its rule is left as is.

The finding itself holds under all 768 listed readings: change runs from -0.1% to +4.1% in A and from
-1.3% to -0.1% in B, so neither reaches squeeze (>= +5%) or filler (<= -5%).

## Blind result (checks.csv)

| Row | T194 A | Recount A | T194 B | Recount B |
|---|---:|---:|---:|---:|
| n | 146 | 146 | 383 | 386 (fail) |
| Glyphs before | 31.6 | 31.97 (fail) | 44.4 | 44.67 (fail) |
| Other lines | 30.8 | 31.23 (fail) | 44.6 | 44.99 (fail) |
| Change | +2.4% | +2.37% | -0.5% | -0.70% (fail) |
| p | .0645 | .0634 | .3703 | .1847 (fail) |

F196's four restatements: the two A rows pass, the two B rows fail. Both rule rows pass.

No single listed reading matches all eight counts and changes. Each value except B n is matched by some
reading (grid.csv). sensitivity.csv varies one step at a time.

## Why (exploratory)

T194 drops any word that is not all a-z after cleaning (`scripts/t130_133.py:20`), including words with
`?`, `@nnn;` or an apostrophe. I had listed dropping the `?` character, not the word.

This also changes which lines count as ending in -m (line_differences.csv):

| Line | Source line | Last word in ZL3b | T194 |
|---|---:|---|---|
| f24v.1 (A) | 1032 | `o@146;am` | left out |
| f78r.7 (B) | 4388 | `@176;am` | left out |
| f89r1.20 (A) | 5806 | `chtaii@197;` | counted, on the word before it |
| f116r.1 (B) | 8431 | `{i'h}earamom` | left out |
| f116r.20 (B) | 8461 | `sf?m` | left out |

So f89r1.20 is counted as ending in -m although its last word does not, against the stated rule.

B's p is fragile to this: keeping those words moves it from about .34 to .17 with all else as in the plan
(convention.csv). The verdict on squeeze or filler does not change.

## What ran

Data: dl/ivtff/ZL3b-n.txt, SHA-256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc. The
copy T194 read, voynich_20261028/data/ZL3b-n.txt in the research checkout, has the same hash. Python
3.14, standard library, `nice -n 10`. Run from the worktree root.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1320_recount.py DATA results/t1320` (first try, stopped on a locus outside any paragraph) | 1 |
| the same after amending plan.md, output to run1.log | 0 |
| the same into a second folder, then `cmp` on all six outputs: identical | 0 |
| `python3.14 -I -B scripts/t1320_convention.py DATA results/t1320` | 0 |
| the same into a second folder, then `cmp` on all four outputs: identical | 0 |
| T194's own `t194()`, called with the four path arguments its imports read, output in original_t194.log | 0 |

The first call of `t194()` without those arguments exited 1 on import.

## Unstated steps

See unstated.csv.

## Text slips

1. `tasks.csv:1321` (T1320) and issue #923: "No script for T194 is in the repository" is wrong. The T194
   row at `tasks.csv:195` names `t193_200.py`, and the file is there.
2. `tasks.csv:1321`: "by section". T194 splits by Currier language (`results/t193_200.md:17`).
3. `tasks.csv:195` says "not paragraph-final". The code drops the last line of each block without reading
   `<$>` (`scripts/t156_161.py:17`, `scripts/t193_200.py:42`). Four of its 740 blocks end on a line
   without `<$>`: f68r1.7, f84r.36, f84v.45, f84v.51.

No slip found in the numbers of `results/t193_200.md:19-20` or `findings.csv:197`.
