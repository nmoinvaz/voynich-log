# T1756 plan: does an ordinary scribe repeat the abbreviation choice he just made?

Issue #1362. A new test, not a recount. It is the ordinary-scribe version of T1693 (#1296). Only real
manuscripts are counted. Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1752's list of manuscripts and T1747's counts: pages, twin tokens per page and `V`.
* T1736's score (page leans) and T1752's score (consecutive pages lean alike).
* T1693's result on the Voynich: +1.02 points, p .0507.
* `scripts/t1756_repeat.py check` passed, on toy data only.
* No unit of this test has been counted. No agreement between consecutive tokens of any manuscript has
  been computed.

## A weakness of the rule, stated before any value

The null permutes forms within page x place cells, with all twin words pooled. It holds the page's lean
and the place on the line, but **not the word**. Some words are abbreviated far more often than others.
If a word, or a pair of words with like rates, tends to follow itself or each other, neighbors agree more
often than the null expects with no habit of repeating the last choice. Words that alternate give the
opposite bias. T1693 had no such term: it compared different words and held each twin.

The issue's rule decides as written. A reading with the word held (page x place x word cells) is reported
beside the verdict to show how much rests on this.

## Data

As T1752: the files of `results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`, checked by the loader
on every run that reads the corpus. No IVTFF file is read, though the assignment message names them: the
corpus is T1736's medieval manuscripts, and the Voynich's value is quoted from T1693's report.

The 11 manuscripts of `results/t1752/manuscripts.json`: D1, D4, H1, H3, H4, H5, H7, H9, H11, H12, H13.

`scripts/t1756_repeat.py` imports T1752's and T1693's scripts and stops unless these hashes hold:

| Reused file | SHA-256 |
|---|---|
| `scripts/t1752_pool.py` | `95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c` |
| `scripts/t1693.py` | `f9238bc77242134b63ed18ca16138a468c8654f9ae9473fd5c1f60a676b9ad14` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `results/t1752/manuscripts.json` | `a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3` |

T1752's own pins cover its loader chain (T1747, T1736, T1731, T1663, T1616). Every step that reads the
corpus stops unless each manuscript's counts equal T1747's.

## Units

* **Twins:** T1747's list per manuscript, from mid-line counts.
* **Pages:** T1752's scored pages, those with at least 5 twin tokens in T1747's counts (mid-line tokens of
  lines with 4 or more words). Choice: "pages as T1752" includes that floor. All pages are read beside it.
* **Twin token:** any word on the page that is the full or the abbreviated form of one of the manuscript's
  twins. Choice: every word of every line counts, the first and last and those of short lines included,
  since the issue's places name them.
* **Reading order:** the loader's order of lines within a page, then word order within the line.
* **Unit:** two twin tokens with no other twin token between them on the page. Choice: they may be the same
  word or not, on one line or across line breaks, with any number of other words between. A word whose
  twin cannot be told (abbreviated with no expansion, or in a German line whose word counts differ) is
  passed over. No unit crosses a page.
* **Place:** line-first (first word of its line), line-final (last word) or mid-line. Choice: the word of
  a one-word line is line-first.
* **Form:** abbreviated or full. Two tokens agree if both are abbreviated or both are full.

## Statistic and null

* **Excess**, in points: 100 x (agreeing units - expected agreeing units) / units, both sums pooled over
  all manuscripts. This is T1693's agreement excess.
* **Expected:** choice: the exact mean over all permutations within page x place cells, not the mean of
  the 10,000 drawn.
* **Null:** 10,000 permutations of the forms within page x place cells, all twins pooled. Both tokens of a
  unit move. Each page has its own generator, seeded from 1756, the manuscript and the page number.
* **p** = (1 + permutations with at least the observed agreements) / 10,001, one-sided upper.

T1693's permutation code cannot be used: it permutes only the second word of a unit, and here a token is
in two units. `t1693.solve` (bisection) and its `.01` cut are reused. The script's `check` compares the
exact mean and variance, and the permutation law, with every order on small pages.

## Power forecast (from counts alone, before any agreement)

`counts.json` holds, per page, the sequence of places and the number of abbreviated tokens in each place.
The forecast reads nothing else.

* A **planted copy** redeals the forms within each page x place cell, keeping each cell's count. Then, in
  reading order, each token takes the form of the token before it on the page with probability `c`. A
  change carries along a chain. This is T1693's plant.
* `c` is found by bisection (20 steps, the same random draws at every step, seed 17561) so that the mean
  excess over 200 copies, each against its own margins, is 2 points.
* 1,000 new copies (seed 17562). Choice: each copy's p comes from the exact mean and variance of its
  permutation law (`z` with a continuity correction, p below .01 when `z > 2.3263`), which saves 10,000
  permutations per copy.
* **Bar:** at least 970 of 1,000 with p below .01. Else **control-failed**, and the excess that would give
  97% is found by bisection and reported.
* **Negative, part 1** (seed 17563): 1,000 copies with `c = 0`, at most 20 with p below .01. A true 1%
  test misses this bar with probability .0015.

## Controls (scored before the manuscripts)

Each copy goes through the same 10,000 permutations as the manuscripts.

* **Positive** (seed 17564): 20 planted copies at the same `c`. At least 18 with p below .01.
* **Negative, part 2** (seed 17565): 20 copies with `c = 0`. At most 1 with p below .01. A true 1% test
  misses this bar with probability .017.

A gate that misses: **control-failed**, and the manuscripts are not scored.

## Decision

| `p` | Verdict |
|---|---|
| below .01 | supported: ordinary scribes repeat their last choice |
| above .05 | refuted |
| .01 to .05 | mixed |

A hash mismatch, a bug, or a difference between two runs stops the task. No bar changes after a value is
seen.

## Reported, not deciding

Each with the same permutations unless said.

* Units of the same word against units of different words.
* Units within a line against units across a line break.
* Each manuscript alone, and the pool without H1.
* **Word held:** the same test with forms permuted within page x place x word, all units and each split
  above, and without H1.
* Herne hand-made (ground-truth) pages only and machine-read (HTR) pages only.
* All pages, without the 5-token floor.
* The Voynich beside it: T1693's `IT2a` excess +1.02, p .0507. Not the same quantity: T1693 takes
  neighboring words of two different twins on one line, holds twin, page and third of the line, and
  permutes the second word only.

## What the statistic cannot tell apart

* A repeated choice from anything else that varies within a page and place: a change of hand or exemplar
  within a page, a column or line that is crowded and forces abbreviation, a passage with its own habit.
* A scribe's habit from a transcription's: most Herne pages are machine readings, and a model may resolve
  a run of faint words alike.
* The Herne expansions are not hand-checked. Latin scribes are not tested.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes. No value depends on set order.

```
python3.14 -B -s scripts/t1756_repeat.py check
PYTHONHASHSEED=0 sh scripts/t1756_run.sh counts    <dl> results/t1756 <scratch>
PYTHONHASHSEED=0 sh scripts/t1756_run.sh calibrate <dl> results/t1756 <scratch>
PYTHONHASHSEED=0 sh scripts/t1756_run.sh forecast  <dl> results/t1756 <scratch>
PYTHONHASHSEED=0 sh scripts/t1756_run.sh control   <dl> results/t1756 <scratch>
PYTHONHASHSEED=0 sh scripts/t1756_run.sh score     <dl> results/t1756 <scratch>
```

The plan, then counts with forecast, then control, then score are committed and pushed in that order.
All steps are then made again under `PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`.
