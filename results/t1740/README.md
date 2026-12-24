# T1740: independent recount of T434c

## Verdict: supported
All 285 deciding values match under the reviewed code's conventions, both control gates pass in ZL and IT2a,
and the call follows: after a plant stem the next word opens toward line-start forms
(R .670 ZL, .641 IT2a; recount .6702 and .6411).

Of 186 non-deciding values, 185 match. One fails:
- summary.md, line 35: "o rises (.24 vs .17 and .17)". The post-stem o share it cites is .2454
  (t434r.md section 5 prints .245), which rounds to .25. A rounding slip; the direction holds.

## What the match rests on
- Exact rows (counts, D_PG, D_LS, R of the manuscript, glyph table, poured D_PG) match to the printed digit.
- Draw-based rows are weak checks for the positive and negative controls. Which words get swapped varies so much
  between seeds that the tolerance is about +-.26 to +-.34. The CI ends of the manuscript rows are tighter
  (about +-.02 to +-.08).

## Blind pass (before reading the code)
`recount_blind.csv`, parse as in plan.md, pushed first.

| Value | T434c | Blind ZL / IT2a |
|---|---|---|
| R | .670 / .641 | .654 / .609 |
| PG words | 599 / 652 | 745 / 768 |
| stem pages | 101 / 103 | 111 / 112 |

The counts differ because of the unstated steps below. One gate failed under the planned parse: the ZL Timm
pour gave D_PG -.121 (-.237 to -.013), which excludes 0. The planned parse poured into stem pages only. The
reviewed code pours into every paragraph line and gives +.031 (-.084 to +.141). The Timm gate therefore depends
on where the stream starts falling, which the report does not state.

The blind script also scored the manuscript rows before its control rows. `reviewed.csv` prints controls first.

## Unstated steps
`unstated.csv` lists them. `unstated_effects.csv` (exploratory) switches the main ones back one at a time:
R stays between .639 and .704 in ZL and between .600 and .675 in IT2a.

## Text slips in T434c's files
1. results/t434/summary.md line 9, finding F496 (findings.csv line 497), results/t434/t434c.md lines 9 and 35,
   results/t434/t434c_controls.md lines 9 and 20, scripts/t434c_restart_after_stem.py line 161: the positive
   control is called "half the post-stem words swapped for line starts". The code first replaces every
   post-stem word with a mid-line word of its page, then half of those with line-start words of other pages.
   No real post-stem word is left. The script's docstring says this correctly.
2. results/t434/summary.md line 35: o share .24 should be .25 (above).

## What ran
From the worktree root, one process at `nice -n 10`. All exit 0.

| Command | Output |
|---|---|
| `python3 -I scripts/t1740_recount.py` | recount_blind.csv |
| `python3 -I scripts/t1740_reviewed.py` | reviewed.csv |
| `python3 -I scripts/t1740_checks.py` | checks.csv |
| `python3 -I scripts/t1740_unstated.py` | unstated_effects.csv |

- Each of the first two ran twice: byte-identical (`cmp`).
- reviewed.py under PYTHONHASHSEED 0 to 4 without -I: identical.
- reviewed.py was rerun after a main guard was added for t1740_unstated.py: identical.
- Exploratory, after the blind pass: the reviewed script itself,
  `python3 -B -I scripts/t434c_restart_after_stem.py ~/Source/voynich-research none none none <scratch>`,
  exit 0, writes a t434c.md byte-identical to the committed one.
- Data: the IVTFF files in ~/Source/voynich-log/dl/ivtff are byte-identical to the voynich-research copies the
  reviewed code reads.
