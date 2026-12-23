# T1635 plan: does Currier A drift along the line when the classes are pooled?

Issue #1238. A new test, not a recount. T1633 found that the glyph choices of 12 classes, pooled, drift
along the inside of a line in GC2a. This asks whether Currier A, pooled the same way, drifts as B does at
A's size. GC2a decides. IT2a is exploratory. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue's rule leaves open.

## The premise does not hold

The issue's hypothesis says that pooled over all 15 classes A has the power to answer. **A does not have 15
classes.** Under the same floors, re-listed within A from type counts ([pairs.md](pairs.md)):

| File | A's eligible classes | B's, on all its lines |
|---|---|---|
| GC2a | 3: `ch/sh a/o l/r` | 8: `ch/sh o/qo t/k a/o ch/k d/e d/k l/r` |
| IT2a | 2: `ch/sh l/r` | 6: `ch/sh o/qo t/k a/o d/e l/r` |

Of the four classes that carry 90% of T1633's Q (`d/e ch/d a/o k/sh`), GC2a's A holds only `a/o`. The test
is run as the issue fixed it. A verdict speaks for these classes only.

Q is a sum, so it grows with the number of classes. A draw of B's lines at A's size may list more classes
than A, which pushes B's Q up and A toward "below B". The issue's rule stands. A second reading that keeps
only A's classes in each draw is reported beside it.

## What has been seen

- T1607's [score](../t1607/score.md) by language, GC2a, with whole-file twin lists: A's D is `ch/sh`
  +.0393 (p .003), `o/qo` +.0383 (p .058), `t/k` +.0276 (p .076). B's are +.0641, +.0347, +.0418. So A's
  `ch/sh` drift is already seen, and `supported`, which needs A's p above .05, is unlikely. That is a
  forecast.
- T1607's and T1633's whole-file D for all 15 classes, and T1619's class list and null widths.
- T1612 compared A with B pair by pair. Its issue says it could decide only one pair.
- For this task, before this plan: type counts by group, and the time of 200 shuffles of one B draw.
- Not seen: D of `a/o` or `l/r` within A or B, and any Q of one language.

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
| `scripts/t1633.py` | `178cda91952d215e37e4b70f0133ecff6d5f338ce18da67fda4946ab7ca90429` |
| `results/t1635/pairs.json` | `601bd7926c9451559a7c1c6717f947063c3c517f47c4522574f077e70a2adc4d` |

## Loader, groups, classes

- Loader, units and D: T1600's, as T1633 ran them ([plan](../t1633/plan.md)).
- Groups: A and B are the lines whose page has `$L` A or B. Lines with no language are in neither. A hand
  is `$H`.
- Classes: T1607's `ch/sh`, `o/qo` (T1600's key `o`) and `t/k` (key `t`), listed by T1600's `twins`, and
  T1619's substitution classes. A twin has 30 or more mid-line tokens in the group scored. A class is
  eligible with 5 or more twin pairs. Choice: "same floors" is both, for the three pairs too.
- The lists for A, B and each hand are in `pairs.json`, committed with this plan. The script stops if the
  loader gives other lists.
- Choice: a class's family, for the plant, is its twins' X words less any listed Y word, as T1619 takes it.
  This applies to the three pairs too.

## Statistic and null

- T1633's Q: per class, D over its SD across shuffles; Q is the sum of the squares. T1633's `null_rows`,
  `observed_row` and `Pool` are called as they stand.
- Null: 10,000 shuffles of mid-line words within each line, first and last words fixed,
  `random.Random(1635)`, one stream per group scored.
- p = (1 + shuffles with Q at or above the observed Q) / 10001.

## B at A's size

- 200 draws. Draw k takes 1,385 of B's 2,397 lines (GC2a) without replacement, keeping file order,
  `random.Random("1635:draw:k")`. Choice: lines, not pages, as the issue says.
- Each draw re-lists its own twins and runs its own 10,000 shuffles, so its Q is made as Q_A is. A draw
  with no eligible class has Q = 0.
- Percentiles by nearest rank: the 2.5th is the 5th smallest Q of 200, the 97.5th the 195th.

## Controls, scored first

On copies of A shuffled within each line, against A's own null.

- Planted size per class of A: the median of B's D over the draws that hold the class (sign as in B).
  Choice: if fewer than 100 draws hold it, B's D on all its lines; if B's lines do not list it, no plant.
  This step (`plant`) reads positions in B, and makes no Q. A's observed D is not computed.
- Plant: T1619's move, through T1633's `joint_copy`, all A's classes in one copy. A negative size is the
  same move mirrored.
- Choice: move probabilities are set together, because classes share words. A first value is the target
  over the class's gain (mean D per unit probability from a solo plant at 0.2). Then 8 rounds add
  (target - achieved) / gain, held within -1 to 1, where achieved is the mean D over 200 calibration
  copies. The signs are fixed by B, not drawn per copy.
- 20 planted and 20 unplanted copies, seeds `1635:planted:k` and `1635:unplanted:k`.
- Positive control (the issue's): at least 18 of 20 planted copies have p below .01.
- Negative control (choice, T1633's): at most 1 of 20 unplanted copies has p below .01.

If either fails, the verdict is `control-failed` and A is not scored.

## Decision

On GC2a, with Q_A over A's classes and the 200 draws' Q over each draw's classes:

| Verdict | Needs |
|---|---|
| supported (a B habit) | p of Q_A above .05, and Q_A below B's 2.5th percentile |
| refuted (a property of the script) | p below .01, and Q_A from the 2.5th to the 97.5th percentile |
| mixed | anything else |
| control-failed | a control misses its bar |
| undecided | two runs under different hash seeds do not give the same bytes |

A Q_A above B's 97.5th percentile is `mixed`.

## Reported, not deciding

- The same verdict rule with each draw's Q over only the classes A also has. If it differs from the
  deciding one, both readings are stated.
- Per class: D and z in A and in B (all lines, B's twins), how many draws hold it, and its median D there.
- Q, p and Q per class for B on all lines and for each Davis hand with its own twin lists. Hand 1 wrote
  1,307 of the 1,385 A lines, so A and hand 1 cannot be told apart.
- How many draws have p below .01 on their own null: how often B shows its drift at A's size.
- IT2a: the same comparison, after GC2a, with no control.

## Time

200 shuffles of one B draw took 0.35 s, so a draw at 10,000 takes about 18 s and 200 draws about 1 h in one
process. That fits the issue's 1.5 h. The second run goes beside the first. IT2a takes about as long again.

## Code and commands

`scripts/t1635.py` imports `scripts/t1619.py` and `scripts/t1633.py`, sets the seed, and edits neither.
Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1635.py check
python3.14 -B -s scripts/t1635.py pairs <dl>
bash scripts/t1635_run.sh plant <dl> <scratch>
bash scripts/t1635_run.sh control <dl> <scratch>
bash scripts/t1635_run.sh score <dl> <scratch>
bash scripts/t1635_run.sh explore <dl> <scratch>
```

`t1635_run.sh` makes a phase under `PYTHONHASHSEED` 0 and 1 and compares the two byte for byte. No value
depends on set order. The control is committed and reported before `score`.
