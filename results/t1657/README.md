# T1657: does the sh-then-q link cross a line break?

**Verdict: control-failed.** Too few paragraph lines end in an sh or ch twin word. The planted gap of
+.07 is expected to show in 13% of copies against a bar of 95%. No next word was read, so this says
nothing about whether the link crosses a break. Rule and choices: [plan.md](plan.md).

## Deciding values (IT2a)

| Value | Observed | Bar | Result |
|---|---:|---|---|
| Expected share of planted copies with an interval above 0 | .126 | at least .95 | **fails** |
| Planted copies with an interval above 0 | not run | at least 18 of 20 | - |
| 95% interval of the cross-break gap | not computed | above 0, or within -.035 to +.035 | - |

T1652's within-line gap, +14.12 points, has no cross-break value beside it.

## Counts

| Reading | Breaks in paragraphs | Units | sh / ch | Paragraphs | Currier A sh / ch | Currier B sh / ch |
|---|---:|---:|---:|---:|---:|---:|
| IT2a (deciding) | 3,336 | 135 | 42 / 93 | 112 | 16 / 28 | 26 / 64 |
| GC2a (exploratory) | 3,345 | 143 | 41 / 102 | 113 | 14 / 30 | 27 / 71 |

| Reading | Units in twins with both forms | Standard error | Expected share | Units needed |
|---|---:|---:|---:|---:|
| IT2a | 119 | .086 | .126 | 2,140 |
| GC2a | 127 | .085 | .128 | 2,255 |

IT2a has about a sixteenth of the units needed. The expected share stays between .11 and .15 with the
q share at .265, with pooled shares, and on `@P` and `+P` lines alone ([forecast.md](forecast.md)).

The gap for A and B line-final words and the line-start q shares after sh and ch need the next words.
They were not computed.

## What the plan got wrong

- Its table puts 135 units beside the standard error. That error and the share rest on the 119 units
  in twins with both forms. The 2,140 needed counts all units as one twin. The verdict is the same
  with any of these counts.
- Its command list leaves out the repeat script.

No bar was changed.

## Limits

- The forecast is a normal approximation that ignores paragraphs. It takes its q share from ZL3b.
- IT2a and GC2a transcribe the same pages, so they cannot be added to reach the count.

## Commands

From the repository root, Python 3.14 standard library, one process under `nice -n 10`. `<dl>` is the
download folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1657_forecast.py <dl>` | 0 |
| `bash scripts/t1657_repeat.sh <dl> <scratch>` | 0 |

The last command remakes the counts and forecast twice, then under `PYTHONHASHSEED` 0 to 4. Every
comparison with the committed files is byte-identical.
