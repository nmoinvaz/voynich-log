# T1639 plan: do e-run and i-run lengths drift along the line?

Issue #1242. A new test, not a recount. T1607 found that ch/sh, o/qo and t/k choices drift along the
inside of a line in GC2a, and T1633 that 12 other substitution classes drift when pooled. T412d (F446)
found the lengths of `e` runs and `i` runs set neither by the word nor by its neighbors. This asks whether
those lengths drift too. GC2a decides. IT2a is exploratory. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

Mid-line token counts per type in GC2a and IT2a, which give the twin lists ([pairs.md](pairs.md)). The
published values of T1607, T1619 and T1633. What the issue says of T1611 (insertion twins mixed,
D -.0034); its report and twin list were not read, so it may share some twins with this test. No D,
shuffle, planted copy or other position value for any twin below.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |

## Units, loader and statistic

- Loader: T1600's, as T1607 ran it. Paragraph lines, words split at gaps, GC2a read in EVA through T442's
  table, words with `?` or `!` dropped, at least 4 words a line. IT2a is already EVA.
- A unit is `cth ckh cph cfh ch sh`, one `@nnn;` code or one character. A run is a maximal stretch of `e`
  units, or of `i` units. The table writes some v101 glyphs as several (`m` as `iin`, `C` as `ee`), and
  runs are read in that EVA text.
- Twins: two types with 30 or more mid-line tokens each, where the longer is the shorter with one glyph
  added to one of its runs. Choice: the run already exists in the shorter form, so `chdy`/`chedy` (no run
  against a run of one) is not a twin. A type can be in two twins (`ain`/`aiin`/`aiiin`).
- GC2a has 12 `e` twins and 9 `i` twins, as does IT2a. Each file has its own list.
- Rightwardness is index / (words - 1), mid-line words only. D is T1600's: the longer form's mean minus
  the shorter form's, per twin, weighted by the twin's tokens. **D above 0: the longer run sits further
  right. D below 0: the shorter run does.**

## Null

10,000 shuffles of mid-line words within each line, first and last words fixed, `random.Random(1639)`, one
stream per file, both classes read from the same shuffles. Two-sided p = (1 + shuffles with |D| at or
above the observed |D|) / 10001. The smallest reachable p is .0001, under Holm's first step of .005.

## Positive control, scored first

Per GC2a class, on copies of GC2a shuffled within each line.

- Plant: T1600's `copy_of` and `calibrate`. A moved word swaps with a word outside the family further
  right. The move probability is set by bisection so the mean D over 200 copies is +.03.
- Choice: each class is planted and judged in its own copies.
- Choice, as in T1619: the family is the class's longer forms, less any that is also a shorter form. So
  `aiin`, the longer form of `ain` and the shorter of `aiiin`, is not moved. The planted D is the class
  total, not the same in each twin.
- 20 planted and 20 unplanted copies. Seeds are strings starting `1639:`.
- Choice: a copy passes with two-sided p at or below .005 (.01 over 2), which passes Holm whatever the
  other class does. A planted copy also needs D above 0.
- Decidable: at least 18 of 20 planted copies pass and at most 1 of 20 unplanted.

A class that fails is undecided, and its observed D is not computed in either file.

## Holm and decision

Choice: Holm is over the two classes even if one is undecided. So the smaller p needs .005 or less, and the
second then .01 or less. A lone decidable class needs .005. A class passes in either direction.

| Condition, taken in this order | Verdict |
|---|---|
| no class is decidable | undecided |
| at least one decidable class passes Holm | supported (the free choices drift) |
| both are decidable and both unadjusted p are .05 or more | refuted |
| otherwise | mixed |

The last row includes one class undecided with the other not passing, as the issue's "mixed otherwise"
reads.

Abstain: `undecided` if two runs under different hash seeds do not give the same bytes. A loader whose twin
lists differ from the committed ones stops the run.

## Reported, not deciding

Per class: D, the mean rightwardness of each side, which length sits further right, twins in each
direction and the length-stratified difference. D and unadjusted p for Currier A, B and unmarked pages,
read from the same shuffles. IT2a has the same values for the classes that are decidable in GC2a, with its
own Holm and no control.

## Code and commands

`scripts/t1639.py` imports `scripts/t1600.py`, which stays unedited. It sets the seed and the shuffle
count, adds IT2a to `FILES` and replaces `family`. The loader, `statistic`, `stratified`, `nulls`,
`copy_of` and `calibrate` are called as they stand.

Python 3.14, standard library, `nice -n 10`, one process.

```
python3.14 -I -B scripts/t1639.py check
python3.14 -I -B scripts/t1639.py pairs <dl>
bash scripts/t1639_run.sh control <dl> <scratch>
bash scripts/t1639_run.sh score <dl> <scratch>
```

The control is committed and posted before `score`. `t1639_run.sh` makes a phase under `PYTHONHASHSEED` 0
and 1 and compares the two byte for byte. Set order reaches no output: lists are sorted, sets are used for
membership only and copy seeds are strings.
