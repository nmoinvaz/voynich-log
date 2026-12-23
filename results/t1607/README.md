# T1607: do glyph choices drift along the inside of a line?

**Verdict: supported.** All three pairs pass their control gate and then pass in GC2a. Away from the
first and last word of a line, `ch`, `o` and `t` words sit further right than their `sh`, `qo` and `k`
twins. Rule and choices: [plan.md](plan.md).

## Control (deciding)

Bar: at least 18 of 20 planted copies pass, and at most 1 of 20 unplanted. The plant is the full ZL3b D.

| Pair | Planted target | Mean planted D | GC2a null q99 | Target / q99 (bar 1.5) | Planted pass (bar 18) | Unplanted pass (bar 1) | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| ch / sh | +0.0542 | +0.0548 | +0.0169 | 3.21 | 20 | 1 | passes |
| o / qo | +0.0335 | +0.0331 | +0.0189 | 1.77 | 19 | 0 | passes |
| t / k | +0.0389 | +0.0412 | +0.0185 | 2.11 | 20 | 0 | passes |

## GC2a (deciding)

A pair passes with all three: D above the null's 99th percentile, the length-stratified difference above
0, and at least 2/3 of its twin pairs in the stated direction.

| Pair | A | B | D | Null q99 (D above) | p | Length-stratified (above 0) | Twins ahead (bar) | Result |
|---|---:|---:|---:|---:|---:|---:|---|---|
| ch / sh | 0.480 | 0.427 | +0.0567 | +0.0169 | .001 | +0.0563 | 19/19 (13) | passes |
| o / qo | 0.527 | 0.492 | +0.0343 | +0.0189 | .001 | +0.0405 | 20/23 (16) | passes |
| t / k | 0.550 | 0.500 | +0.0395 | +0.0185 | .001 | +0.0467 | 21/25 (17) | passes |

p = .001 is the floor of 1,000 shuffles.

![GC2a observed D against planted and unplanted copies and each pair's null](score.svg)

## Reported, not deciding

- The three other loader readings (`*P` lines in, dropped words holding their places, `!` kept as sh)
  pass for all three pairs.
- D is above 0 for all three pairs in Currier A and B and in hands 1, 2 and 3.

| Group | ch / sh | o / qo | t / k |
|---|---|---|---|
| Currier A | passes | fails | fails |
| Currier B | passes | passes | passes |
| hand 1 | passes | fails | fails |
| hand 2 | passes | passes | fails |
| hand 3 | passes | passes | passes |
| hands 4, 5 and unmarked | fail | fail | fail |

  Groups have no power gate, so a group that fails is not evidence against the drift there. Every group is
  in [score.md](score.md).
- ZL3b (exploratory) repeats T1600: D +0.0542, +0.0335, +0.0389.

## How far this goes

- GC2a is another transcription of the same pages, not new text. It shows the drift does not come from
  ZL3b's readings or its alphabet.
- The plants were sized from ZL3b, a transcription of those pages. The control shows the test can see an
  effect that large. It says nothing about smaller ones.
- The unplanted copies are T1600's, seed for seed. Their counts were known before this run.
- This is a measure of word position. It gives no cause and no reading.

## What the plan got wrong

The plan expected a planted copy's mean D to equal its target. The probability is set on 200 copies and
the gate uses 20 others, whose means are +1.1% (ch/sh), -1.2% (o/qo) and +5.9% (t/k) off target. No
verdict depends on it. No bar was changed.

## Departures from T1600

As listed in the plan: `scripts/t1607.py` doubles the target passed to `calibrate` (the full ZL3b D),
writes to `results/t1607/` with T1607 titles, and stops if a logged value changes. `scripts/t1600.py` is
unedited.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library. `<dl>` is the download folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1607.py check` | 0 |
| `python3.14 -B -s scripts/t1607.py pairs <dl>` | 0 |
| `python3.14 -B -s scripts/t1607.py control <dl>` | 0 |
| `python3.14 -B -s scripts/t1607.py score <dl>` | 0 |
| `python3.14 -B -s scripts/t1607_graph.py` | 0 |
| `bash scripts/t1607_repeat.sh <dl> <scratch>` | 0 |

The last command remakes `pairs`, `control` and `score` under `PYTHONHASHSEED` 0 to 4, two seeds at a
time, and compares the six outputs of each with the committed ones. All 30 comparisons are byte-identical.
`pairs.json` also matches T1600's.
