# T1623: does the line drift differ in a paragraph's first line?

**Verdict: control-failed**, for all three glyph pairs. A planted extra drift of +.04 in first lines was
found too rarely to use the test. No observed first-line or other-line D was computed, in IT2a or ZL3b,
so the hypothesis is neither supported nor refuted. Rule and choices: [plan.md](plan.md).

The issue's table of outcomes calls this "undecided" (fewer than 2 decidable pairs). The task and the plan
call it control-failed. Both mean that nothing was scored.

## Control (deciding), IT2a

Counts of 95% intervals out of 20 shuffled copies.

| Pair | Twins | Planted, above 0 (bar 18 or more) | Unplanted, excluding 0 (bar 3 or fewer) | Same drift in both, excluding 0 (bar 3 or fewer) | Gate |
|---|---:|---:|---:|---:|---|
| ch / sh | 18 | 6 | 0 | 4 | control-failed |
| o / qo | 23 | 14 | 1 | 1 | control-failed |
| t / k | 24 | 10 | 1 | 1 | control-failed |

| Pair | Mean difference, planted copies | Mean half-width of the interval | Size planted |
|---|---:|---:|---:|
| ch / sh | +0.0318 | 0.0440 | +0.04 |
| o / qo | +0.0483 | 0.0426 | +0.04 |
| t / k | +0.0404 | 0.0418 | +0.04 |

- The plant worked: calibration put the planted group's D at +.0400 for every pair, and no resample was
  dropped. The misses are a lack of power.
- The interval is about as wide on each side as the effect it has to find.
- Same-drift ch/sh is over its bar by one. It does not change the verdict, since ch/sh also misses the
  positive bar. Over all six negative sets, 8 of 120 intervals excluded 0.

All copies are in [control.json](control.json) and the summary in [control.md](control.md). Twin pairs, from
type counts, are in [pairs.md](pairs.md).

## Not run

- IT2a D by group, and its intervals.
- ZL3b (exploratory).
- Currier A and B.
- The `@` and `+` loci reading.

## What the plan and the rule got wrong

- **Power was not checked before the plant size and bar were fixed.** As a rough figure worked out after
  the control, a half-width of .043 means a standard error near .022. A true difference of +.04 would then
  be found about 45% of the time, and 18 in 20 would need a difference near +.07. No bar was changed.
- **Reading beyond the READMEs.** The task named the T1600 and T1607 READMEs for the twin pairs and the
  plant. They do not spell out the plant, so their `plan.md` files and issue bodies were read too. No
  script of theirs was read.

## Commands

From the repository root. Python 3.10 standard library, one process, below-normal priority (set by the
script). `<dl>` is the download folder.

| Command | Exit |
|---|---:|
| `py -3.10 -B -s scripts/t1623_run.py check` | 0 |
| `py -3.10 -B -s scripts/t1623_run.py pairs <dl>` | 0 |
| `PYTHONHASHSEED=0 py -3.10 -B -s scripts/t1623_run.py control <dl>` | 0 |
| `py -3.10 -B -s scripts/t1623_run.py score <dl>` | 0 |
| `bash scripts/t1623_repeat.sh <dl> <scratch> 4` | 0 |

`score` reads only the control and writes the verdict, since no pair is decidable. The last command remakes
`pairs`, `control` and `score` under `PYTHONHASHSEED=4`. All six outputs are byte-identical to the
committed ones. Only seeds 0 and 4 were tried for the control, because no value depends on set order.
