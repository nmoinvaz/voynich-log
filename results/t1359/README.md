# T1359: recount of T292, partner leaves of a sheet

**Verdict: supported.** Under the reviewed code's conventions all 47 deciding checks match: the 27
manuscript values of `results/t292.md`, the 19 that F294 repeats, and the call. The A+B excess is
-1.027 (-1.481 to -0.633) over 30 sheets, 26 below prediction, so the whole interval is below 0.

T292's rule also requires its Timm controls to pass. Those are out of scope and were not recounted.

The blind first pass does not reproduce the numbers: 40 of 47 deciding checks fail there
(`blind/checks.csv`). It gives 29 sheets and an excess of -1.157 (-2.126 to -0.349), so the sign
and the A+B call agree. Sheet A's interval in that pass reaches 0 (-1.027 to +0.134). The gap comes
mostly from steps that the report and the task rows do not state, above all the features of D.

## What ran

From the worktree root, one process, Python 3.14, standard library only:

| Command | Exit | Output |
|---|---:|---|
| `nice -n 10 python3.14 -I -B scripts/t1359_recount.py results/t1359/blind` | 0 | blind pass, committed before the reviewed code was read |
| `nice -n 10 python3.14 -I -B scripts/t1359_reviewed.py results/t1359` | 0 | `checks.csv`, `sheets.csv`, `unstated.csv` |

Both were run twice more into scratch folders. Every output matched byte for byte (`cmp`).
`t1359_reviewed.py` is a separate implementation and loads nothing from T282, T292 or their imports.
The data is `dl/ivtff/ZL3b-n.txt`, identical (`cmp`) to the copy the reviewed code reads.

The blind script's first run stopped at a sheet with an empty curve. The step added for it is in the
addendum of `plan.md`, committed before anything was scored. The page inventory by sheet had been
listed by then.

## Unstated steps

`unstated.csv` gives the A+B result with each step switched alone, all else as reviewed. These
switches are exploratory: they were run after the results were seen. None of those run moves the
interval to 0.

| Step | Reviewed convention | A+B with the other reading |
|---|---|---|
| D features | T253's set: glyph shares, first, last, start and end pairs, common words, length | blind set: -1.43, 30 sheets |
| Curve pairs | every pair not both on one tested sheet, so focal pages stay in | focal pages out: -1.13, 24 sheets |
| D variance | variance of both pages' words together | within pages: -1.08 |
| Innermost sheet | second recto directly follows first verso in `$P` | highest `$B`: -1.06, 29 sheets |
| Page distance | difference of `$P` letters, which counts lost leaves and foldout panels | extant leaf sides: -1.00 |
| Word filter | a-z words only, `ch sh cth ckh cph cfh` as single glyphs | looser filter: -1.03 |
| Absent distance | nearest, shorter on a tie | both tied: -1.02 |
| Bootstrap | seed 3, percentile indices 50 and 1949 | seed 1359: bounds -1.49 to -0.63 |
| Curve language | same quire and same language as the sheet | not run |
| Empty curve | sheet dropped | no other value possible |

## Text slips

1. `results/t292.md:1` says "(34 sheets)" but every table row scores 30, or a subset of them. 34 sheets
   are eligible. Quire D sheet 2 (B), G sheet 2 (B), Q sheet 1 (A) and Q sheet 2 (B) have no curve
   pairs, because their quire has no other page of their language. `scripts/t292_singulion.py:30`
   drops them and line 46 prints the eligible count. Neither the report nor the task row says so.
2. `tasks.csv:293` says the curve is "built from other-sheet pairs". It includes pairs between the
   focal sheet's pages and other pages (`scripts/t292_singulion.py:22`). Leaving those out would
   score only 24 sheets.
3. `tasks.csv:293`, `findings.csv:295` and `results/t292.md:3` call the distance the "binding
   distance" in pages. It is the difference of `$P` letters, which also steps over lost leaves (for
   example f12) and counts each foldout panel. It is therefore not the distance between pages as
   now bound.

## Files

* `plan.md`: steps and tolerances, written before any count.
* `checks.csv`: one row per value, under the reviewed conventions.
* `sheets.csv`: the 34 eligible sheets with their values.
* `unstated.csv`: effect of each unstated step.
* `blind/`: the first pass.
