# T1600: do glyph choices drift along the inside of a line?

**Verdict: control-failed**, for all three glyph pairs. No observed GC2a value was computed, so the
hypothesis is neither supported nor refuted. Rule and choices: [plan.md](plan.md).

## Control (deciding)

Bar: at least 18 of 20 planted copies pass, and at most 1 of 20 unplanted.

| Pair | GC2a twins | Planted pass (bar 18) | Unplanted pass (bar 1) | Above q99, planted | 2/3 twins, planted | Strata sign, planted | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| ch / sh | 19 | 15 | 1 | 20 | 15 | 20 | control-failed |
| o / qo | 23 | 6 | 0 | 8 | 7 | 20 | control-failed |
| t / k | 25 | 13 | 0 | 13 | 15 | 20 | control-failed |

| Pair | ZL3b D | Planted target (half) | GC2a null q99 |
|---|---:|---:|---:|
| ch / sh | +0.0542 | +0.0271 | +0.0169 |
| o / qo | +0.0335 | +0.0168 | +0.0189 |
| t / k | +0.0389 | +0.0195 | +0.0185 |

![Planted and unplanted copies against each pair's null](control.svg)

- The false-positive side holds. The misses are all on power.
- o/qo: the planted size is below the null's 99th percentile, so fewer than half of the plants could be
  expected to clear it. t/k: the two are about equal.
- ch/sh clears the threshold in every planted copy and falls on the 2/3 twin count.

## ZL3b (exploratory, decides nothing)

A literature check had already touched this file. Positive D means the A form sits further right.

| Pair | A | B | D | Null q99 | p | Length-stratified | Twins in direction | Feaster A / B (ZL 1.7) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ch / sh | 0.478 | 0.426 | +0.0542 | +0.0186 | .001 | +0.0537 | 16/17 | .514 / .434, 21/21 |
| o / qo | 0.528 | 0.494 | +0.0335 | +0.0169 | .001 | +0.0335 | 23/24 | .534 / .468, 23/23 |
| t / k | 0.552 | 0.499 | +0.0389 | +0.0187 | .001 | +0.0468 | 20/23 | .541 / .490 mid-line, 20/22 |

p = .001 is the floor of 1,000 shuffles. Feaster's figures are the issue's, from another ZL version and
possibly other units, so they are not a like-for-like check.

- Currier B passes the three-part rule for all three pairs. Currier A passes for none, with D above 0 in
  all three.
- Hand 2 passes for ch/sh and o/qo, hand 3 for ch/sh and t/k, hand 1 for none.
- Groups have no power gate of their own. Every group is in [score.md](score.md).

Not run, because no pair passed its gate: GC2a by Currier language and hand, and the plan's three other
loader readings.

## What the plan and the rule got wrong

- **The control size.** Half of the ZL3b effect is about the size of GC2a's 99th percentile. The bar of 18
  in 20 was out of reach for o/qo and t/k whatever the manuscript holds. The plan did not check this
  before fixing the rule. No bar was changed.
- **"The test" in the control.** The plan took it as the whole three-part rule. Read as the 99th
  percentile alone, ch/sh would pass (20 planted, 1 unplanted) and o/qo and t/k would still fail, so
  neither supported nor refuted could be reached.
- **One plant or three.** The issue spells out the `ch-` plant only. The plan planted each pair
  separately. If the `ch-` gate alone covered all three, its 15 of 20 also fails all three.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library. `<dl>` is the download folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1600.py check` | 0 |
| `python3.14 -B -s scripts/t1600.py pairs <dl>` | 0 |
| `python3.14 -B -s scripts/t1600.py control <dl>` | 0 |
| `python3.14 -B -s scripts/t1600.py score <dl>` | 0 |
| `python3.14 -B -s scripts/t1600_graph.py` | 0 |
| `bash scripts/t1600_repeat.sh <dl> <scratch>` | 0 |

The last command remakes `pairs`, `control` and `score` under `PYTHONHASHSEED` 0 to 4, two seeds at a
time, and compares the six outputs of each with the committed ones. All 30 comparisons are byte-identical, so nothing depends on set order.
