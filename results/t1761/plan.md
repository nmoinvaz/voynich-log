# T1761 plan: T1755 with a planted correlation the test can reach

Issue #1367. A new test, not a recount. It asks T1755's question: does a medieval scribe's page that
abbreviates one set of words more also abbreviate a disjoint set more? Only real manuscripts are counted.
Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1755 (control-failed): its sets, page counts, size check (11 of 1,000), forecast at correlation .3
  (906), bisection (966 at .344, 974 at .349) and the plant on `z` itself (1,000). All from counts alone.
* T1736: each manuscript's mean `z^2` with all twins pooled.
* T1752: consecutive-page products of the all-twin `z`, and H1's two blocks.
* No `z` of either set, and no product of two sets' `z` on any manuscript.

## Method

[T1755's plan](../t1755/plan.md), unchanged in data, loader, units, sets, statistic, null, plant, bars,
decision rule, abstain conditions and side readings. `scripts/t1761.py` imports `scripts/t1755.py`, pins
its hash, and changes only these:

| Value | T1755 | T1761 |
|---|---:|---:|
| Planted correlation of the two sets' page leans | .3 | .4 |
| Null permutations, `random.Random` | 1755 | 1761 |
| Forecast copies' seed | 17551 | 17611 |
| Control copies' seed | 17552 | 17612 |
| Size copies' seed | 17553 | 17613 |

**Choice:** the issue says "seed (1761)". All five seeds move, the gate seeds as `1761` then 1, 2 or 3,
which is T1755's pattern.

In short:

* Corpus: T1752's 11 manuscripts, from the files of `results/t1616/SHA256SUMS` under
  `~/Source/voynich-log/dl`. No IVTFF file is read, though the assignment message names them.
* Sets: each manuscript's twins ranked by mid-line tokens, odd ranks set 1, even ranks set 2.
* Cell: one page and one set. `z = (O - E) / sqrt(V)`, shares within manuscript, scribe and work.
* Scored pages: at least 3 tokens and `V` above 0 in each set.
* Statistic: mean of `z1` x `z2` over all scored pages. 10,000 permutations of set 2's page `z` within
  manuscript, scribe and work. One-sided `p`.
* Plant: through the labels, a normal lean per page and set with SD .6 log-odds.

## Gates, in order

1. **Counts.** `sets.json` and `pages.json` must be byte-identical to T1755's.
2. **Size check:** 1,000 copies with correlation 0. At most 20 may have `p` below .01.
3. **Power forecast:** 1,000 copies with correlation .4. At least 970 must have `p` below .01. **Choice:**
   on a miss nothing is searched for, and the task stops.
4. **Positive control:** 20 copies with correlation .4. At least 18 must have `p` below .01.

A gate that misses: **control-failed**, and nothing is scored. There is no separate negative control: the
size check is it.

T1755's linear approximation (`weight.json`) puts the expected statistic 3.8 null standard deviations up
at .3, so about 5.1 at .4. The forecast is expected to pass.

## Decision

| `p` | Verdict |
|---|---|
| below .01 | supported: the shared lean is ordinary |
| above .05 | refuted: no shared lean as large as the test can see |
| .01 to .05 | mixed |

A hash mismatch, counts unlike the committed ones, a bug, or a difference between two runs stops the task.
No bar changes after a value is seen.

A refutation speaks of a lean as large as the plant: page leans of SD .6 log-odds correlating at .4. A
weaker shared lean is not excluded.

## Reported, not deciding

T1755's readings: each manuscript alone and its share of the pooled sum, without H1, manuscript only as
the stratum, manuscript-wide shares with permutations within scribe and work, Herne hand-made pages only
and machine-read pages only, and the Voynich's mean products beside them. Also the forecast with the
correlation planted on `z` itself (`zplant.json`, `scripts/t1755_zplant.py`).

## What the statistic cannot tell apart

As T1755's plan: a scribe's lean from a transcription's, a habit about words from one about room, and a
change of exemplar from a lean of one page. The Herne expansions are not hand-checked. Latin scribes are
not tested.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes. No value depends on set order.

```
python3.14 -B -s scripts/t1761.py check
PYTHONHASHSEED=0 sh scripts/t1761_run.sh counts <dl> results/t1761 <scratch>
PYTHONHASHSEED=0 sh scripts/t1761_run.sh size <dl> results/t1761 <scratch>
PYTHONHASHSEED=0 sh scripts/t1761_run.sh forecast <dl> results/t1761 <scratch>
PYTHONHASHSEED=0 sh scripts/t1761_run.sh control <dl> results/t1761 <scratch>
PYTHONHASHSEED=0 sh scripts/t1761_run.sh score <dl> results/t1761 <scratch>
PYTHONHASHSEED=0 sh scripts/t1761_run.sh zplant <dl> results/t1761 <scratch>
sh scripts/t1761_repeat.sh <dl> <scratch>
```

Counts, size and forecast are committed before the control, the control before the score.
