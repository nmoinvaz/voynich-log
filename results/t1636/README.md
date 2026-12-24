# T1636: does a line's last word continue the drift or break it?

**Verdict: control-failed.** A planted break at the last word was seen in 15 of 20 copies, and the bar is 18. No
observed last-word share was computed, in GC2a or IT2a. The question stays open. Rule and choices:
[plan.md](plan.md).

## Control (deciding)

GC2a with each entering twin's last-word token redrawn. `trend` draws from the mid-line fit at the line's end. `mean`
draws from the twin's mid-line share, so it plants a break.

| Arm | Mean E | Intervals including 0 | Intervals excluding 0 | Bar | Result |
|---|---:|---:|---:|---|---|
| trend | -0.0052 | 19 | 1 | 18 or more include 0 | passes |
| mean | -0.0803 | 5 | 15 | 18 or more exclude 0 | **fails** |

![Mean E and interval of the 40 control copies](control.svg)

## Why it failed

Power, as far as the control shows.

| Pair | Twins | Last-word tokens | Mid-line rise, r = 0 to 1 | Expected planted E | Mean-arm draws excluding 0 |
|---|---:|---:|---:|---:|---:|
| ch / sh | 2 | 98 | +0.2529 | -0.1322 | 14 |
| o / qo | 5 | 157 | +0.0298 | -0.0137 | 0 |
| t / k | 3 | 114 | +0.2149 | -0.0924 | 6 |
| mean | 10 | 369 | +0.1659 | -0.0794 | 15 |

- The planted effect on the mean is -0.079. The mean's interval has a half width of 0.062 on average. That leaves too
  little room to see it in 18 of 20.
- The five `o`/`qo` twins that enter rise very little along the line. A break there has almost nothing to break, and
  the pair pulls the mean toward 0.
- No single pair would pass the bar on its own either.

The draws match the expected effect (-0.0803 against -0.0794). The expected values ([expected.md](expected.md)) were
worked out after the control and decide nothing.

## How far this goes

- It says nothing about what the last word does.
- It does not revise T1607. T1607 measured D on 19 to 25 twins per pair. These are the 2 to 5 twins that are also
  common at line ends.
- The entry rule (10 last-word tokens per form) leaves 10 of those twins. A test with more power needs a different
  rule, fixed before any last-word share is read.

## What was not reported

The issue asks for E per pair, the first word, Currier A and B, and IT2a. The plan computes none of them after a
failed gate, so they are absent. All observed edge-word shares remain unseen by this task.

## What the plan got wrong

- It left power to the controls, without an estimate beforehand. The token totals in [pairs.md](pairs.md) were enough
  to make one.
- No bar was changed.

## Twins and loader

The entering twins are in [pairs.md](pairs.md), listed from type counts and committed before the control. The loader
is T1607's: a word with `?` or `!` leaves the line, so the last word is the last kept word.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library. `<dl>` is the download folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1636_lastword.py check` | 0 |
| `python3.14 -B -s scripts/t1636_lastword.py pairs <dl>` | 0 |
| `python3.14 -B -s scripts/t1636_lastword.py control <dl>` | 0 |
| `python3.14 -B -s scripts/t1636_expected.py <dl>` | 0 |
| `python3.14 -B -s scripts/t1636_lastword.py score <dl>` | 0 |
| `python3.14 -B -s scripts/t1636_graph.py` | 0 |
| `bash scripts/t1636_repeat.sh <dl> <scratch>` | 0 |

`score` read the failed gate and wrote [score.md](score.md) without loading a transcription. The last command remakes
`pairs`, `control`, `score` and `expected` under `PYTHONHASHSEED` 0 to 4, two seeds at a time. All 35 comparisons are
byte-identical.
