# T1307: recount of T358's vertical echo (issue #910)

## Verdict: supported

All 59 manuscript values match under the reviewed code's convention, within the tolerances in `plan.md`. They are the six Voynich rows of `results/t358_ZL3b-n.md` and `results/t358_IT2a-n.md` (n, five O/E, z, peak) and the eleven values printed in F354. All n match exactly.

The support depends on conventions that the report and task row do not state. The blind first pass, under `plan.md`'s readings, fails 45 of the 59 checks, 6 of them exact counts (ZL A+B n 19828 against 19984, peak .061 against .053).

The Bible, Italian, German and T331 rows were out of scope and not rebuilt. So T358's verdict rule, which compares against them, was not checked.

## What ran

From the repository root, Python 3.14, standard library only, one process at `nice -n 10`, seed 1307, 1000 permutations.

| Command | Exit | Output |
|---|---:|---|
| `python3.14 -I -B scripts/t1307_recount.py > results/t1307/first_pass.csv` | 0 | blind first pass, pushed before any reviewed code was read |
| `python3.14 -I -B scripts/t1307_final.py results/t1307` | 0 | `checks.csv`, `recount.csv` |
| the same into a second folder, then `cmp` on both files | 0 | identical |
| `python3.14 -I -B scripts/t1307_final.py results/t1307 effects` | 0 | `effects.csv` |

Code read after the first pass: `t358_vertical_echo.py`, `t357_null_audit.py`, `t328_gap_junction.py`, `t348_vertical_avoid.py`, `vx.py` and the glyph pattern in `song_check.py`. None is imported.

## Unstated steps

Details and effects are in `unstated.csv`.

| Step | Convention used by the reviewed code |
|---|---|
| Horizontal place | counted in glyphs, not EVA characters |
| Unreadable words | removed, with their width |
| Lower word starting past the upper line's end | paired with the upper line's last word |
| Null | lower glyphs permuted within page, fifth and line parity, per offset |
| Gaps | only `<->` between two words; `<~>` joins them |
| Line with no kept word | skipped |

## Exploratory: how much the peak depends on them

Looked at after the results, so not part of the verdict. Each convention is set back alone to the plan's reading (ZL A+B):

| Set back | n | O/E at d = 0 | z | Peak |
|---|---:|---:|---:|---:|
| none | 19984 | 1.097 | 6.8 | .052 |
| place in EVA characters | 19984 | 1.077 | 5.3 | .030 |
| unreadable words kept | 20109 | 1.094 | 6.7 | .048 |
| no pair past the end | 19425 | 1.101 | 7.3 | .054 |
| all-word null | 19984 | 1.138 | 8.7 | .090 |

The echo at d = 0 stays positive under each. The peak falls under T358's .05 bar with place in EVA characters or with unreadable words kept.

## Text slips

No printed number is wrong. One wording gap: `results/t358_ZL3b-n.md:3`, `results/t358_IT2a-n.md:3` and T358's row in `tasks.csv` say the upper word is the one above (or covering) the lower word's start. When the lower word starts past the end of the upper line, no word is above it and the code takes the last one. That is 559 of 19984 pairs at d = 0 in ZL3b and 447 of 19328 in IT2a.
