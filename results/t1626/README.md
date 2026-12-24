# T1626: fading ink and the line drift

Verdict: **control-failed**, for all three glyph pairs. The planted fade was not
detected, so no manuscript D, clean-word ratio or doubt slope was scored. The
test says nothing about whether the drift is the scribe's or the ink's.

## Deciding values

Positive control, 20 planted copies, arm in which all three readers see the
faded stroke. A copy counts when the doubt slope interval is above 0 and the
clean-word ratio interval is below 1.

| Pair | Slope above 0 | Ratio below 1 | Both | Bar | Gate |
|---|---:|---:|---:|---:|---|
| ch / sh | 14 | 0 | 0 | 18 | control-failed |
| o / qo | 20 | 0 | 0 | 18 | control-failed |
| t / k | 20 | 0 | 0 | 18 | control-failed |

Negative controls, added by the plan:

| Pair | Sham slope above 0 | Sham ratio below 1 | Bar |
|---|---:|---:|---:|
| ch / sh | 0 | 0 | at most 2 |
| o / qo | 0 | 1 | at most 2 |
| t / k | 1 | 0 | at most 2 |

Power floor. Every pair clears it.

| Pair | Clean A twins | Clean B twins | Bar |
|---|---:|---:|---:|
| ch / sh | 1,039 | 735 | 30 each |
| o / qo | 1,019 | 1,168 | 30 each |
| t / k | 714 | 1,305 | 30 each |

3,850 ZL3b paragraph lines, 1,825 aligned in all three readers, 827 clean
throughout. 10,172 of 11,268 mid-line words on aligned lines are clean.

The verdict is the same if one failing pair is taken to sink the whole test. It
is also the same in the reported arm where only ZL3b sees the fade: the best
pair there reaches 1 of 20.

![planted copies](control.svg)

## What the rule got wrong

**The clean-word filter censors a misreading instead of undoing it.** A faded
`sh` read as `ch` leaves the clean words, but the `sh` it was does not come back.
The `sh` tokens left behind still lean left, so D on clean words stays raised.

`censor.md` shows this on synthetic lines with no drift (D = 0.0000) and the
same fade. The fade alone makes the drift, yet the clean words keep most of it.

| Arm | D all words | D clean words | Clean / all |
|---|---:|---:|---:|
| all three readers faded | +0.0130 | +0.0100 | 0.77 |
| only ZL3b faded | +0.0130 | +0.0068 | 0.52 |

In the deciding arm, a drift made wholly by the fade gives a ratio of 0.77. That
is above the 0.5 bar. An interval of the widths seen here could include 1 and
exclude 0.5, and the rule would then call the drift the scribe's choice. The
supported branch should not be trusted in a rerun of this rule.

**The ratio interval is too wide for a fade of this size.** The fade moves the
ratio by a fraction of the interval width.

| Pair | Mean planted ratio, all three | Median interval width | Mean planted ratio, ZL3b only | Median interval width |
|---|---:|---:|---:|---:|
| ch / sh | 0.914 | 0.41 | 0.882 | 0.44 |
| o / qo | 1.031 | 0.29 | 1.016 | 0.34 |
| t / k | 0.984 | 0.32 | 0.939 | 0.39 |

**The control shows the manuscript roughly.** A planted copy is the real text
with a small fade added, so its values in `control.json` lie near the real ones.
A later test of clean-word D on these pairs is not blind.

## Reported, not deciding

ch/sh disagreement by third: mid-line words on aligned lines that ZL3b reads with
an initial `ch` or `sh`. No interval.

| Reader | Third | Words | Reads the other of ch/sh | Reads differently at all |
|---|---|---:|---:|---:|
| IT2a | left | 1,129 | 0.97% | 5.40% |
| IT2a | middle | 1,326 | 0.23% | 4.37% |
| IT2a | right | 963 | 0.73% | 6.54% |
| GC2a | left | 1,129 | 0.71% | 6.64% |
| GC2a | middle | 1,326 | 0.30% | 5.13% |
| GC2a | right | 963 | 0.62% | 6.96% |

Swaps between ch and sh do not rise toward the right.

## Commands

`<dl>` is the `dl/` folder of the main checkout. All ran under `nice -n 10`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1626.py check` | 0 |
| `python3.14 -B -s scripts/t1626.py counts <dl>` | 0 |
| `python3.14 -B -s scripts/t1626.py control <dl>` | 0 |
| `python3.14 -B -s scripts/t1626.py score <dl>` | 0 |
| `bash scripts/t1626_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1626_censor.py` | 0 |
| `python3.14 -B -s scripts/t1626_graph.py` | 0 |

`t1626_repeat.sh` remakes the counts, control and score files under
`PYTHONHASHSEED` 0 to 4 and compares each with the committed copy. All were
byte-identical, so there is no spread to report. `censor.md` and `control.svg`
were also byte-identical on a second run.

`t1626_censor.py` was written after the control failed. It changes no verdict.
