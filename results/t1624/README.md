# T1624: is the line drift carried by the previous word's ending?

**Verdict: supported.** Away from the first and last word of a line, `ch` and `t` words sit further right
than their `sh` and `k` twins even among words that follow the same last glyph. Holding that ending fixed
leaves 100% and 99% of the drift in IT2a. It is a habit of place that this junction does not carry.
`o / qo` is undecided: its positive control failed. Rule and choices: [plan.md](plan.md).

## Control (deciding, IT2a)

Bar: at least 18 of 20 planted copies reach p below .01, and at most 1 of 20 unplanted.

| Pair | Tokens | Move probability | Mean planted D | Planted pass (bar 18) | Unplanted pass (bar 1) | Gate |
|---|---:|---:|---:|---:|---:|---|
| ch / sh | 4,144 | 0.269 | +0.0309 | 20 | 0 | passes |
| o / qo | 4,954 | 0.294 | +0.0314 | 17 | 0 | **fails** |
| t / k | 4,601 | 0.294 | +0.0315 | 19 | 0 | passes |

## IT2a (deciding)

Bars for a habit of place: stratified D with p below .01 and share at least .5. For carried by the
junction: share under .25 or p above .05.

| Pair | Stratified D | p | Unstratified D | p | Share | Outcome |
|---|---:|---:|---:|---:|---:|---|
| ch / sh | +0.0513 | .0001 | +0.0513 | .0001 | 1.000 | habit of place |
| o / qo | not computed | | not computed | | | undecided |
| t / k | +0.0437 | .0001 | +0.0440 | .0001 | 0.994 | habit of place |

p = .0001 is the floor of 10,000 permutations. 40 of 25,726 mid-line words follow an unreadable word and
leave the test. In both pairs D is above 0 after each of the four commonest endings, `y n l r`.

![D with the previous ending held and merged, per pair and transcription](score.svg)

## GC2a (exploratory, no control)

| Pair | Stratified D | p | Unstratified D | p | Share |
|---|---:|---:|---:|---:|---:|
| ch / sh | +0.0551 | .0001 | +0.0561 | .0001 | 0.982 |
| o / qo | +0.0392 | .0001 | +0.0333 | .0001 | 1.176 |
| t / k | +0.0402 | .0001 | +0.0417 | .0001 | 0.963 |

The T1607-style D on all mid-line twin tokens repeats T1607: +0.0567, +0.0343, +0.0395.

## Previous endings along the line (not deciding)

IT2a, last glyph of the previous word, as a share of mid-line words by third of the line:

| Ending | first third | middle third | last third |
|---|---:|---:|---:|
| `y` | 38.2% | 43.8% | 42.6% |
| `n` | 17.6% | 16.1% | 16.0% |
| `l` | 15.8% | 16.9% | 16.4% |
| `r` | 17.9% | 14.2% | 15.6% |
| `s` | 2.8% | 3.0% | 3.1% |
| `m` | 0.5% | 0.8% | 1.0% |
| `o` | 4.4% | 2.6% | 2.7% |
| other | 2.7% | 2.5% | 2.5% |

The endings do shift, mostly between the first third and the rest. The shift does not account for the
drift. Every ending's D and the GC2a shares are in [score.md](score.md).

## How far this goes

- Only the last glyph of one previous word is held. Other carriers, such as line length or a word further
  back, are not excluded.
- IT2a and GC2a transcribe the same pages. Neither is new text.
- The label permutation treats tokens of a cell as exchangeable and ignores that some share a line.
- The control shows the test can see a shift of +.03. The observed D are larger.
- This is a measure of word position. It gives no cause and no reading.

## What the plan got wrong

- **Power was not checked.** The issue fixed a plant of +.03 and the plan did not compare it with the
  null's spread. For `o / qo` it was marginal: the three misses have D of +0.010, +0.016 and +0.016. In
  GC2a that pair's 99th percentile is +0.0238, so +.03 is only 1.26 times it. T1607 asked for 1.5.
- **The unplanted side** passes about 1 time in 100 by construction, as the plan says. It checks the code
  only.

The verdict does not depend on either point: both decidable pairs are habit of place. No bar was changed.

## Commands

From the repository root, one process, `nice -n 10`, Python 3.14 standard library. `<dl>` is the download
folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1624.py check` | 0 |
| `python3.14 -I -B scripts/t1624.py pairs <dl>` | 0 |
| `bash scripts/t1624_run.sh control <dl>` | 0 |
| `bash scripts/t1624_run.sh score <dl>` | 0 |
| `python3.14 -I -B scripts/t1624_graph.py` | 0 |
| `bash scripts/t1624_repeat.sh <dl> <scratch>` | 0 |

The last command makes `pairs`, `control` and `score` a second time and compares all six outputs with the
committed ones. All are byte-identical. Both runs used `-I`, so string hashing differed between them.
`scripts/t1624.py` reads `scripts/t1600.py` from commit 27611ce7, so that commit must be in the clone.
