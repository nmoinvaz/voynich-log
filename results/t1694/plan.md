# T1694 plan: does the hand repeat the stroke count it made in the previous word?

Issue #1297. A new test, not a recount. It asks whether a run-length twin (`chedy` / `cheedy`,
`dain` / `daiin`) takes its longer form more often after a word with a long run of the same stroke on
the same line, with page and place on the line held. No decoding: word forms and their places are
counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1639's twin lists with their mid-line token counts. T1679's plan and code, T1607's and T1600's
  loader, T1663's loader.
* Counts of drawing-gap marks in the input files (`IT2a` has them, `GC2a` has none).
* No unit, no predecessor class and no form against its predecessor.
* Near earlier results, read as logged. F043 (T043): neighbors that differ by one `e`- or `i`-run step
  show no counting up or down. F446 (T412d, T412d2): a word's `e` and `i` run counts show no tie to the
  neighbor's junction glyph. Neither compares the run lengths of neighboring words.

## Inputs

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/ZL3b-n.txt` | drawing gaps for `GC2a` only | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t1679/t1639_pairs.md` | twin lists, same bytes as `results/t1639/pairs.md` | `c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e` |

No solver is run. `solver/` on origin/main is not used.

## Loader

* T1607's loader, page by page as T1663 calls it: `P*` loci with locators `@` and `+`, words with `?`
  or `!` dropped, `'` removed, lines with 4 or more readable words. `GC2a` is rendered to EVA with the
  T442b table. `IT2a` is read as written.
* This task also keeps each word's place in the raw line and the mark before it, to tell neighbors and
  drawing gaps. The script stops unless its readable words equal the T1663 loader's, line by line.
* A page is an IVTFF page id. Its Currier language is `$L`, a missing value being `?`.
* Drawing gap: `<->` or `<~>`. `GC2a` marks none. Choice: in `GC2a`, a line that has a gap in `ZL3b`
  or `IT2a` (same page and locus number) gives no units, as T442's loader does for files without gap
  marks.

## Twins

T1679's: T1639's list for the same file, without `aiiin`/`aiin` (`aiin` is also the longer side of
`aiin`/`ain`). 12 `e` twins and 8 `i` twins per file. The script stops unless the pooled mid-line
count of every listed word equals T1639's.

## Units

A unit is one token `w` with all of these:

1. `w` is a side of a twin and is mid-line: not the first or last readable word of its line. Choice:
   the issue says T1679's twins, and T1679 counts mid-line tokens only.
2. The word just before it in the raw line is readable. An unreadable word is not skipped over.
3. No drawing gap lies between the two. An uncertain space (`,`) separates words like `.`.
4. The previous word `p` is not a side of `w`'s own twin. Choice: the issue says "of a different word
   type". Read literally (`p` differs from `w`), the rule would depend on the form that is permuted: a
   `qokeedy` before `qokeedy` would be dropped but kept before `qokedy`, which pushes the excess below
   0 with no habit at all. Excluding both sides of the twin does not depend on the form.
5. `p` contains the stroke: `e` for an `e` twin, `i` for an `i` twin. `p` is **long** if its longest
   run of that letter is 2 or more, else **short**.

Position third: `3 i // (n - 1)` for readable word `i` (from 0) of an `n` word line. Choice: T1607
measures a word's place as `i / (n - 1)` over readable words; this cuts that in thirds.

Stratum: page x class x twin x third.

## Statistic

* For a class `c` (`e` or `i`): `D_c` is the share of longer forms among units after a long run minus
  the share after a short run, pooled over strata. A class with no unit of one kind is left out.
* `D` is the mean of `D_c` weighted by each class's number of units.
* Null: 10,000 permutations of the form (longer or shorter) among the units of each stratum,
  `random.Random(1694)`, one generator per file. The predecessor stays with its place.
* Excess: observed `D` minus the mean `D` of the permutations.
* p = (1 + permutations at or above the observed `D`, with a 1e-12 slack) / 10,001. One-sided.

## Planted copies

Within each stratum the forms are redealt with the odds of the longer form after a long run multiplied
by `exp(t)`, the stratum's number of longer forms kept (Fisher's noncentral hypergeometric, drawn from
its exact distribution). One `t` serves both classes. `t` is set by bisection so that the exact expected
excess of `D` is .04. A copy passes if its p against the file's null is below .01.

## Gates, in order

1. **Counts**, committed with the forecast: per file, units, units after a long and a short run, strata,
   and strata that can vary. Longer-form totals are counted per stratum only, never against the
   predecessor.
2. **Forecast**, from those margins alone: 1,000 planted copies (choice), `random.Random(16941)`
   (choice). At least 970 must pass. Else **control-failed**: the excess at which 970 of the same
   seed's copies would pass is reported, and the manuscript is not scored.
3. **Positive control**: 20 planted copies, `random.Random(16942)` (choice). At least 18 must pass.
   Else **control-failed**, and the manuscript is not scored.
4. **Unplanted null arm**, beside the control, not deciding: 20 copies with `t = 0`,
   `random.Random(16943)` (choice). The count that passes is reported.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` from the score and leaves `IT2a` alone.
An `IT2a` failure stops both. The planted copies test the scoring code and the power for an effect of
this shape; forecast and control from one generator are not two separate checks.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (the hand repeats the stroke count just made): p < .01.
3. **refuted**: p > .05.
4. **mixed**: otherwise.

**Abstain** (undecided, stop and report): a hash mismatch, a loader check that fails, a bug, or two
runs that differ. No bar changes after a value is seen.

## Reported, not deciding

* `D`, excess and p for `e` and `i` apart, for each Currier language and for each class within each,
  from the same permutations.
* **Other stroke**: the same statistic where the previous word's run is of the other letter (`i` runs
  before an `e` twin, `e` runs before an `i` twin). Its units are those whose `p` contains the other
  letter, with their own permutations (seed 1694). A motor habit predicts an excess near 0.
* **Literal word-type reading**: rule 4 replaced by "`p` differs from `w`", to show what the choice
  changes. Its excess carries the downward bias described above.
* `GC2a`, the whole score.

## What the statistic cannot tell apart

* A scribe's habit from a transcriber's: stroke runs are counted by eye, and a reader may carry the
  last count to the next word.
* A stroke-count habit from any other link between neighboring words that goes with run length, such as
  a habit of which word follows which.
* A repeat from a short state of a few words or lines that sets run length.

## Commands and reproducibility

Python 3.10, standard library, one process at below-normal priority.

```
python -B -s scripts/t1694_run.py check
python -B -s scripts/t1694_run.py counts <dl>
python -B -s scripts/t1694_run.py forecast <dl>
python -B -s scripts/t1694_run.py control <dl>
python -B -s scripts/t1694_run.py score <dl>
bash scripts/t1694_repeat.sh <dl> <scratch>
```

Counts and forecast are committed before the control, the control before the score. Then all are made
again under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`.
