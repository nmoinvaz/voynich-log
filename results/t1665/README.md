# T1665 · Line-turn dittography (#1268)

**Verdict: control-failed.** The Latin positive control missed its bar in both
transcriptions, so the manuscript was not scored. No observed turn-repeat
count, O/E or p exists for the Voynich text.

![Latin control copies against the page null](latin_control.svg)

## Deciding values

| Gate | ZL3b | IT2a | Bar | Result |
|---|---:|---:|---:|---|
| Latin with 1% planted, copies with p < .01 | 0/20 | 0/20 | >= 18 | **fail** |
| Latin as poured, copies with p < .01 | 0/20 | 0/20 | <= 1 | pass |
| Power forecast, planted copies with p < .01 | 1000/1000 | 1000/1000 | >= 970 | pass |

## Counts, committed before any scoring

| | ZL3b | IT2a |
|---|---:|---:|
| Paragraph lines | 4024 | 4023 |
| Turns | 3234 | 3262 |
| Turns planted (1%) | 32 | 33 |
| Latin as poured: mean O / mean E | 2.2 / 43.4 | 1.8 / 44.5 |
| Latin planted: mean O / mean E | 34.2 / 43.4 | 34.7 / 44.4 |
| Forecast copies, planted: mean O / mean E | 41.4 / 9.8 | 42.0 / 9.5 |
| Forecast copies, unplanted, p < .01 (not deciding) | 6/1000 | 6/1000 |

T404 counted 3311 and 3277 line breaks. The turn counts here are lower mainly
because a turn with an unreadable edge word is left out; this run did not break
the difference down.

## Why the control failed

Running Latin seldom puts the same word twice in a row. As poured, it has about
2 turn repeats where the page null expects about 43. The 32 or 33 planted
repeats lift it to about 34, still below the expectation, and no copy reached
p < .01. The plan noted this risk before the run. The bar was kept.

## What the issue's rule got wrong

The planted bar assumes that a text without dittography sits at the null. Latin
sits far below it. Two readings:

- **As fixed (applied):** control-failed.
- **Not applied:** the forecast says the test would see a 1% plant in a text
  whose turns start at the shuffled-word null (E about 10 on the Voynich's word
  lists). That holds only if the manuscript's turns start there. A text that
  avoids immediate repeats, as Latin does, could hide a 1% dittography under
  this null. For such a text, a "refuted" would not rule out copying.

T061 found adjacent repeats inside Voynich lines at or above chance (A 98 vs
89.9 expected, B 191 vs 156.2). So the Latin problem may not apply to the
manuscript. That result says nothing about the line turn itself.

A follow-up would need a baseline for how often the text itself repeats a word
at once, away from the turn. The issue asked for the within-line ratio only as
a side report. The manuscript's turn counts are still unseen, so such a rule
can be fixed blind to them.

## Not run

O/E by Currier language, near repeats, the within-line comparison and the list
of turn repeats belong to the scored part, which the rule stops.

## Commands

| Command | Exit |
|---|---:|
| `sh scripts/t1665_run.sh controls` (two runs, `PYTHONHASHSEED` 0 and 1, `cmp` 0) | 0 |
| `python3.14 -B -s scripts/t1665_graph.py` | 0 |

`scripts/t1665_score.py` was not run. Values are in `controls.json`, one row
per Latin copy. Plan and scripts were committed in b6a3026a, the control
results in 76ec4676.
