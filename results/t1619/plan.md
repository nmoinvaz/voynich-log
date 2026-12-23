# T1619 plan: which other glyph choices drift along the line?

Issue #1222. A new test, not a recount. T1607 found that ch/sh, o/qo and t/k choices drift along the
inside of a line in GC2a. This asks whether other single-unit substitutions drift too. GC2a decides.
IT2a is exploratory. No decoding: positions of words are measured.

Written before any position is computed for these classes. "Choice" marks a step the issue leaves open.

## What has been seen

Mid-line token counts per type in GC2a and IT2a, which give the class list
([pairs.md](pairs.md)). T1607's published values for its three pairs. No D, shuffle, planted copy or
other position value for any class below.

## The issue's rule cannot be met above 10 classes

T1607's p is (1 + shuffles at or beyond D) / (1 + shuffles). With 1,000 shuffles it cannot go below
1/1001 = .000999. Holm's first step over m classes needs p at or below .01/m.

| Decidable classes | First Holm step | Reachable with 1,000 shuffles |
|---:|---:|---|
| 10 | .001000 | yes |
| 11 | .000909 | no |
| 12 | .000833 | no |

If no p reaches the first step, Holm rejects nothing. With 11 or more decidable classes the verdict
would be `refuted` whatever the data showed. GC2a has 12 eligible classes.

## Amendment: 10,000 shuffles decide

Approved by the coordinator and recorded 2026-12-23 09:33 PST, before any position was computed for
these classes. It was first proposed in this plan at `bb65430b`.

p comes from 10,000 shuffles, floor .0001, in place of the issue's 1,000. The seed and the stream are
the same, so the first 1,000 shuffles are the issue's. The .01 level, Holm and every other bar stay.

Reason: the table above. The issue's own figure makes its Holm bar unreachable for this class count.

The 1,000-shuffle result is reported beside it as the reading "as written".

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |

## Loader, units and statistic

T1600's, as T1607 ran them ([plan](../t1600/plan.md)): paragraph lines, words split at gaps, GC2a read in
EVA through T442's table, words with `?` or `!` dropped, at least 4 words a line. A unit is `cth ckh cph
cfh ch sh`, one `@nnn;` code or one character. Rightwardness is index / (words - 1), mid-line words only.
D is the X minus Y mean difference within twin pairs, weighted by the pair's tokens. The
length-stratified difference and the twin count in direction are T1600's too. IT2a is already EVA.

## Classes and twins

- A twin pair is two types of equal unit length that differ in exactly one unit, each with 30 or more
  mid-line tokens in that file.
- Choice: a class is the unordered unit pair X/Y, at any place in the word. X is the unit that sorts
  first, which matches the issue's a to o, l to r and d to s.
- Eligible: 5 or more twin pairs. Each file has its own list.
- Left out: `ch/sh`, `k/t` and `ckh/cth`, the last because T1607's t/k pairs include it. o/qo is an
  insertion, so no class holds it.
- GC2a has 12 eligible classes: `a/o ch/d ch/k ckh/d cth/d d/e d/k e/o k/sh l/o l/r o/y`. IT2a has 9.
  The twins are in [pairs.md](pairs.md).
- Classes share words, so their results are not independent. Holm does not need them to be.

## Null

1,000 and 10,000 shuffles of mid-line words within each line, first and last words fixed,
`random.Random(1619)`, one stream per file for all classes. Two-sided p = (1 + shuffles with |D| at or
above the observed |D|) / (1 + shuffles).

## Positive control, scored first

Per eligible GC2a class, on copies of GC2a shuffled within each line.

- Plant: T1600's `copy_of` and `calibrate`, unchanged. A moved word swaps with a word outside the family
  further right. p is set by bisection so that the mean D over 200 copies is +.03.
- Choice: the family is the class's listed X words, less any that is also a listed Y word. T1600's family
  was every word of a glyph form. For a substitution that would move Y twins too, since a Y word can
  hold X elsewhere.
- 20 planted and 20 unplanted copies. Seeds are strings starting `1619:`.
- Choice: a copy passes with two-sided p at or below .01/12 = .000833. Such a p passes Holm whatever
  the other classes do. A planted copy also needs D above 0.
- Decidable: at least 18 of 20 planted copies pass and at most 1 of 20 unplanted.
- Reading "as written": a copy passes by T1607's three-part rule on 1,000 shuffles (above the null's
  99th percentile, length-stratified difference above 0, 2/3 of twins), with the same bars.

A class that fails gets no GC2a value under that reading.

## Decision

Per decidable GC2a class, two-sided p, then Holm over the decidable classes. A class passes when its
adjusted p is .01 or less, in either direction.

| Decidable classes | Passing | Verdict |
|---|---|---|
| 0 | | control-failed |
| 1 or 2 | any | undecided |
| 3 or more | at least half | supported (the drift is general) |
| 3 or more | none | refuted (it belongs to the three pairs) |
| 3 or more | otherwise | mixed |

Reported, not deciding: each class's D, mean rightwardness of each side, the side further right, twins
with D's sign and the length-stratified difference. IT2a has the same values for all its eligible
classes from 10,000 shuffles, with its own Holm and no control.

## Departures from T1607

`scripts/t1619.py` imports `scripts/t1600.py` and leaves both earlier scripts unedited. It sets `SEED`,
adds IT2a to `FILES`, replaces `family` and sets the shuffle count at run time. The loader, `statistic`,
`stratified`, `judge`, `nulls`, `copy_of` and `calibrate` are called as they stand. The pair, control and
score drivers are new, because T1600's are built around its three pairs, a ZL3b plant size and its
three-part verdict.

## Commands

Python 3.14, standard library, `nice -n 10`.

```
python3.14 -B -s scripts/t1619.py check
python3.14 -B -s scripts/t1619.py pairs   <dl>
bash scripts/t1619_run.sh control <dl> <scratch>
bash scripts/t1619_run.sh score <dl> <scratch>
```

The control is committed before `score`. No value depends on set order: lists are sorted and copy seeds
are strings. Each output is still made again under another `PYTHONHASHSEED` and compared byte for byte.
