# T1636 plan: does a line's last word continue the mid-line drift or break it?

Issue #1239. A new test, not a recount. T1607 found that `ch`, `o` and `t` words sit further right
mid-line than their `sh`, `qo` and `k` twins, with the first and last words dropped. This asks whether the
last word carries that trend on. GC2a decides. IT2a is exploratory. No decoding: forms and positions of
words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue's rule leaves open.

## What has been seen

- T1607: GC2a's mid-line D for the three pairs (+0.0567, +0.0343, +0.0395), on its larger mid-line twin
  lists, and the mid-line token counts of those twins.
- This task, so far: the entering twins from type counts ([pairs.md](pairs.md)), with each twin's mid-line
  counts and its edge-word tokens of both forms together. No position, fit or edge-word form split has been
  printed or stored. The entry rule itself bounds a twin's edge share: each form has 10 or more.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |

## Loader and units

- As T1607: `scripts/t1600.py`'s loader, called and not edited. Paragraph loci (`@` or `+`, type `P`),
  GC2a read in EVA through T442's v101 table, IT2a as it stands. A word with `?` or `!` is dropped, and a
  line needs 4 kept words.
- Choice: as in T1607's deciding reading, a dropped word leaves the line before positions are counted. So
  the "last word" is the last kept word. The reading where dropped words keep their places, and an
  unreadable last word counts for nothing, is reported and does not decide.
- Rightwardness r = index / (words - 1). Mid-line: 0 < r < 1. Last word r = 1, first word r = 0.
- Twins as T1607: ch/sh (`ch`- and `sh`-), o/qo (`o`- and `qo`-), t/k (one `t` read as `k`). A is `ch`,
  `o` or `t`.
- A twin enters with 10 or more last-word tokens and 30 or more mid-line tokens in each form.

Entering GC2a twins for the last word:

| Pair | Twins | Last-word tokens |
|---|---:|---:|
| ch / sh | 2 | 98 |
| o / qo | 5 | 157 |
| t / k | 3 | 114 |

Every pair has an entering twin, so the deciding mean is over all three. The samples are small. The
controls say whether they are enough.

## Statistic

- Per pair, over mid-line tokens of its entering twins: y = 1 for the A form, 0 for B. Least squares of y
  on r within twins. Choice: both y and r are centered on their twin means (the within-twin estimator). The
  predicted share of twin t at position x is mean_t(y) + slope x (x - mean_t(r)).
- E = observed A share of the last words minus the predicted share at r = 1, token-weighted over twins.
  Predicted shares are not clipped to 0..1.
- Deciding value: the unweighted mean E of the pairs that have a twin.
- Mid-line rise from r = 0 to r = 1: the slope. Choice: the refute bar h is half the absolute value of the
  mean of the three slopes on the observed lines, a fixed number (not resampled).
- Interval. Choice: 1,000 resamples of all kept lines with replacement, `random.Random(1636)`, the fit
  remade in each. 95%: the 25th and 975th smallest of the 1,000 values. It excludes 0 if the low end is
  above 0 or the high end below 0.

## Controls, scored first

Both are GC2a with each entering twin's last-word token redrawn, A or B. They use how many last words each
twin has, not which form. Seeds are `1636:<arm>:<pair>:<k>`, k = 0..19. Each copy gets the same 1,000
resamples.

| Arm | A-form probability for twin t | Pass bar |
|---|---|---|
| trend | the fitted share at r = 1, clipped to 0..1 | interval includes 0 in at least 18 of 20 |
| mean | the twin's mid-line share, mean_t(y) | interval excludes 0 in at least 18 of 20 |

If either arm misses its bar the verdict is `control-failed`, and no observed last-word share of GC2a or
IT2a is computed.

What the arms do not show. The trend arm draws from the fit itself, so it carries no fit error while the
interval does: it is an easy bar, not a coverage test. The mean arm's effect is slope x (1 - mean r), so
it shows the test can see a last word that drops the trend altogether, not a smaller break.

## Verdict, on the mean E and its interval

In this order:

| Outcome | Verdict |
|---|---|
| no entering twin in any pair | undecided |
| a control arm misses its bar | control-failed |
| interval excludes 0 | supported: the last word breaks the trend |
| interval includes 0 and lies within [-h, +h] | refuted: the last word continues the trend |
| otherwise | mixed |

The sign of E is reported with the verdict. A supported verdict says the last word differs from the
trend, not why.

## Reported, not deciding

- E and its interval per pair.
- First word against r = 0. Choice: its own twin list by the same rule with first-word tokens.
- Currier A and B. Choice: the whole file's last-word twins, with the fit made inside the language.
- T1607's three other loader readings (`*P` lines in, dropped words keeping places, `!` words kept), each
  with its own twin list.
- IT2a, last and first word, each with its own twin list. No control of its own.
- How many lines have an unreadable first or last word.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1636_lastword.py check
python3.14 -B -s scripts/t1636_lastword.py pairs   <dl>
python3.14 -B -s scripts/t1636_lastword.py control <dl>
python3.14 -B -s scripts/t1636_lastword.py score   <dl>
bash scripts/t1636_repeat.sh <dl> <scratch>
```

The control is committed before `score`. Each output is then made again under `PYTHONHASHSEED` 0 to 4 and
compared byte for byte.
