# T1624 plan: is the line drift carried by the previous word's ending?

Issue #1227. A new test, not a recount. Away from the first and last word of a line, `ch`, `o` and `t`
words sit further right than their `sh`, `qo` and `k` twins (T1607, GC2a). The junction rule ties a
word's first glyph to the previous word's last glyph. If word endings shift along the line, that rule
alone would move the choice. This test holds the previous ending fixed. IT2a decides. GC2a is
exploratory. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

- The twin lists in [pairs.md](pairs.md), for IT2a and GC2a, from mid-line type counts alone.
- T1607's unstratified GC2a values and T1600's ZL3b values.
- No IT2a position, and no stratified value in either file, has been read for this task.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` at 27611ce7 | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |

`scripts/t1624.py` reads `t1600.py` from that commit and uses its loader, glyph units, twin rule and
statistic. It edits no earlier file.

## Loader and units

- As T1607: loci with locator `@` or `+` and a type starting `P`; words split at `.`, `,`, `<->` and
  `<~>`; a word with `?` or `!` is dropped; GC2a is read in EVA through T442's v101 table.
- A dropped word leaves the line before positions are counted. A line needs 4 kept words.
- Rightwardness is index / (words - 1). A unit is one mid-line token of a twin word. A word in two twin
  pairs counts in both, as in T1607.
- Choice: the previous word is the one physically before the token in the file, across uncertain spaces
  and drawing gaps too. If it was dropped as unreadable, the token leaves this test.
- Choice: its ending is its last glyph unit, where `cth ckh cph cfh ch sh` and one `@nnn;` code are
  single units. Eight strata: `y n l r s m o` and `other`.

## Statistic

- A cell is one twin pair after one ending. It is used only if it holds both twins.
- Stratified D: the mean over cells of (mean rightwardness of A tokens - that of B tokens), weighted by
  the cell's token count.
- Unstratified D: the same tokens with the endings merged, one difference per twin pair, weighted the
  same way.
- Share: stratified D / unstratified D.

## Null

10,000 permutations of the A/B labels within cells, `random.Random(1624)` afresh for each null. One-sided
p = (1 + permutations at or above D) / 10,001. The smallest possible p is .0001, below both bars used
(.01 and .05). Choice: the unstratified D gets the same test with labels permuted within twin pairs.

## Positive control, scored first

Per pair, on IT2a.

- A copy permutes the labels within cells. A planted copy then moves each A token one mid-line slot
  right, 1 / (words - 1), with probability p. A token already in the last mid-line slot stays. No other
  word moves and the ending stays with the token.
- Choice: p = .03 / s, where s is the mean step available to a token over all tokens in the pair's cells.
  Labels are random within a cell, so the expected stratified D of a planted copy is +.03. p above 1
  fails the gate.
- 20 planted and 20 unplanted copies, seeds `1624:planted:<pair>:<k>` and `1624:unplanted:<pair>:<k>`.
- A copy passes if the stratified D has p below .01 against its own cell-label null. An unplanted copy
  has the manuscript's positions per cell, so it shares the manuscript's null.
- Gate: at least 18 planted and at most 1 unplanted pass. A pair that fails is `undecided`, and its IT2a
  values are not computed.

An unplanted copy is a draw from its own null, so it passes about 1 time in 100 by construction. The
negative side checks the code, not the choice of null.

## Decision

A pair is decidable if it passes the gate and, as a choice, its unstratified D is above 0 with p below
.05. Without that there is no drift in IT2a to attribute, and a high p on the stratified D would read as
"carried by the junction" when nothing was there to carry. Such a pair is `undecided`.

| Pair outcome | Condition on a decidable pair |
|---|---|
| habit of place | stratified D with p below .01, and share .5 or more |
| carried by the junction | share under .25, or p above .05 |
| neither | otherwise |

| Verdict | Condition |
|---|---|
| supported (a habit of place) | 2 or more pairs are habit of place |
| refuted (carried by the junction) | 2 or more pairs are carried |
| control-failed | otherwise, fewer than 2 decidable pairs and 2 or more failed the gate |
| undecided | otherwise, fewer than 2 decidable pairs |
| mixed | otherwise |

No correction for the three pairs: the issue fixes the bars.

## Reported, not deciding

- GC2a, all three pairs, with its own twin lists. No control is run on it.
- The stratified D within each ending.
- The share of each previous ending among mid-line words, by third of the line (`3i // (words - 1)`,
  capped at the last third).
- The T1607 statistic on all mid-line tokens of each file.

## Limits set in advance

- Only the last glyph of one previous word is held. A surviving drift says that this junction does not
  carry it. It does not exclude other carriers, such as line length or a word further back.
- The label permutation treats tokens of a cell as exchangeable and ignores that some share a line.

## Commands

Python 3.14, standard library, one process, `nice -n 10`. `<dl>` is the download folder.

```
python3.14 -I -B scripts/t1624.py check
python3.14 -I -B scripts/t1624.py pairs   <dl>
python3.14 -I -B scripts/t1624.py control <dl>
python3.14 -I -B scripts/t1624.py score   <dl>
```

The control is committed before `score`. `control` and `score` are then run again into another folder
and compared byte for byte. `-I` leaves string hashing random, and every order that matters is sorted or
fixed by the file.
