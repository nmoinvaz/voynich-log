# T1633 plan: do the other glyph choices drift along the line, pooled?

Issue #1236. A new test, not a recount. T1607 found that ch/sh, o/qo and t/k choices drift along the
inside of a line in GC2a (Feaster's drift, ICVM 2022). T1619 could not see a drift of .03 in any one of
12 other substitution classes. This pools the 12 into one sign-free statistic. GC2a decides. IT2a is
exploratory. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

- T1619's class list, twins and mid-line token counts ([pairs.md](../t1619/pairs.md)).
- T1619's null widths per class ([null.md](../t1619/null.md)), its planted copies and move probabilities.
- T1607's published values for its three pairs.
- No observed D of the 12 classes, in GC2a or IT2a, and no Q.

From T1619's widths, a planted +.03 in every class adds about 64 to Q. The null mean of Q is near 12, the
class count. So the control is expected to pass. That is a forecast, not the control.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t1619.py` | `00a0ea70aad98f4514a783f7f0ab52948117a783b9b4901504fedc2bc9e5b966` |

## Loader, units, classes

- Loader, units and statistic: T1600's, as T1607 ran them ([plan](../t1600/plan.md)). Paragraph lines,
  words split at gaps, GC2a read in EVA through T442's table, words with `?` or `!` dropped, at least 4
  words a line. IT2a is already EVA. A unit is `cth ckh cph cfh ch sh`, one `@nnn;` code or one character.
- Classes and twins: T1619's committed `results/t1619/pairs.json`, eligible classes only. GC2a has 12:
  `a/o ch/d ch/k ckh/d cth/d d/e d/k e/o k/sh l/o l/r o/y`. IT2a has 9. The script stops if the loader
  gives other lists.
- Per class, D is T1600's: the X minus Y mean rightwardness difference within twin pairs, weighted by the
  pair's tokens. Rightwardness is index / (words - 1), mid-line words only.

## Statistic and null

- Null: 10,000 shuffles of mid-line words within each line, first and last words fixed,
  `random.Random(1633)`, one stream per file. Each shuffle gives all classes' D together, so shared
  words are carried into the null.
- z_c = D_c / SD_c. SD_c is the SD of class c's D over the 10,000 shuffles. A within-line shuffle gives
  every D a mean of exactly 0, so no centering is needed.
- Q = sum of z_c squared. Each shuffle's Q uses the same SD_c.
- p = (1 + shuffles with Q at or above the observed Q) / 10001. The smallest reachable p is .0001, under
  the .01 bar.

## Positive control, scored first

On copies of GC2a shuffled within each line, with the manuscript's null (the plant keeps each line's
mid-line words).

- Plant: T1619's. A family word (the class's X words less any listed Y word) moves with probability p by
  swapping with a word outside the family further right.
- Choice: all 12 classes are planted in one copy, one after another in the order listed.
- Choice: each class's sign is drawn at random per copy. A negative sign is the same plant mirrored, so
  the family moves left.
- Choice: the move probabilities are set together. Classes share words, so one plant dilutes another.
  Start from T1619's p and do 6 rounds of p x .03 / achieved, where achieved is the mean of sign x D over
  200 calibration copies with random signs. The achieved values are reported per class.
- 20 planted and 20 unplanted copies. Seeds are strings starting `1633:`.
- Gate: at least 18 of 20 planted copies have p below .01, and at most 1 of 20 unplanted copies.
- Reported, not deciding: 20 copies planted at T1619's own p, unadjusted.

If the gate fails, the verdict is `control-failed` and no observed D is computed.

## Decision

On GC2a's observed Q:

| p | Verdict |
|---|---|
| below .01 | supported (the drift reaches other choices) |
| .01 to .05, both included | mixed |
| above .05 | refuted |

Abstain: `undecided` if two runs under different hash seeds do not give the same bytes. A loader whose
lists differ from T1619's committed ones stops the run.

## What `supported` would not show

`ch/d`, `ch/k` and `k/sh` swap a glyph of T1607's pairs, and `ckh/d` and `cth/d` swap a benched gallows.
A drift that belongs to `ch`, `sh`, `k` or `t` can therefore raise Q. The issue's rule pools them, and it
stays. Q over the classes holding none of `ch sh k ckh cth` (`a/o d/e e/o l/o l/r o/y`), and over the rest,
is reported with its own null. It decides nothing.

## Reported, not deciding

- z_c per class with its sign, its share of Q, and p of Q with that class left out.
- The length-stratified difference per class, as T1600 computes it.
- IT2a: the same values from its 9 classes and its own 10,000 shuffles.
- The share of classes whose sign puts the form with fewer strokes further right. Classes with equal
  counts are left out of the share.

Stroke counts, fixed here before any sign is seen. Choice: strokes, not ink area.

| Glyph | Strokes | Read as |
|---|---:|---|
| `e` | 1 | one curve |
| `a` | 2 | curve and minim |
| `o` | 2 | two curves |
| `d` | 2 | two curves crossing |
| `l` | 2 | two crossing strokes |
| `r` | 2 | minim and plume |
| `y` | 2 | loop and tail |
| `ch` | 3 | two curves and a bar |
| `k` | 3 | two uprights and a loop |
| `sh` | 4 | `ch` and a plume |
| `ckh` | 6 | `ch` and `k` |
| `cth` | 7 | `ch` and `t`, which has one loop more than `k` |

The form with fewer strokes is then: `d` in `ch/d`, `ckh/d`, `cth/d` and `d/k`; `e` in `d/e` and `e/o`;
`k` in `k/sh`. `a/o`, `ch/k`, `l/o`, `l/r` and `o/y` are ties.

## Code and commands

`scripts/t1633.py` imports `scripts/t1619.py`, which imports `scripts/t1600.py`. It sets the seed, and
calls the loader, `statistic`, `totals`, `shuffled_totals`, `stratified` and T1619's class reader as they
stand. It keeps each shuffle's D values together, which T1600's `nulls` does not. Its joint plant is
T1600's `copy_of` loop over several families; `check` asserts they agree for one family.

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1633.py check
bash scripts/t1633_run.sh control <dl> <scratch>
bash scripts/t1633_run.sh score <dl> <scratch>
```

The control is committed and reported before `score`. `t1633_run.sh` makes a phase under
`PYTHONHASHSEED` 0 and 1 and compares the two byte for byte. No value depends on set order.
