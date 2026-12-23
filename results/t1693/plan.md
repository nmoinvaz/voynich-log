# T1693 plan: does the hand repeat the twin form it wrote in the previous word?

Issue #1296. A new test, not a recount. No decoding: word forms and their places are counted.

Written 2026-12-23 12:58 PST and pushed before any count of units and before any agreement. "Choice"
marks a step the issue leaves open.

## What has been seen

* The twin lists of each file, from mid-line type counts, and their number (18, 23 and 24 pairs in
  `IT2a`; 19, 23 and 25 in `GC2a`).
* `scripts/t1693.py check` passed: toy data, and the loader against T1607's on both files.
* No unit has been counted. No agreement between neighbors has been computed. Earlier tasks saw
  related values: the sh-then-q link (T1652) and agreement with the line above (T1631).

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/ZL3b-n.txt` | drawing gaps for `GC2a` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | v101 table | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `results/t442/t442b_tables.json` | v101 to EVA | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

## Units

* **Loader:** T1607's (`t1600.load`): `P*` loci with locators `@` and `+`, words with `?` or `!`
  dropped, lines with 4 or more words kept. `GC2a` is rendered to EVA. The script keeps each word's
  written place and the separator before it. `check` confirms that its words equal T1607's.
* **Twins:** the T1600 plan's rule, listed per file from mid-line type counts, each form 30 or more.
  Choice: `IT2a` gets its own list, not `GC2a`'s. `t/k` includes `cth`/`ckh` (`chcthy`/`chckhy`), as
  that rule says.
* **Neighbors:** two words next to each other as written, separated by `.` or `,`. A dropped word
  between them, or a drawing gap (`<->`), means they are not neighbors. Choice: every word of the
  line counts, the first and last included, as the issue names no limit.
* **Unit:** two neighbors that are tokens of two **different twins** of the same pair. Choice: "of
  different word types" is read as this. Two words of one twin (`chedy chedy`, `chedy shedy`) are left
  out whatever their forms. Leaving out only identical words would drop agreements and keep
  disagreements, since the filter would depend on the form being tested. So a permutation never
  changes which units count.
* A word in two pairs (such as `otedy`) has one form per pair. It counts once in each pair in which
  its neighbor shares that pair, and each pair's forms are permuted on their own.
* **GC2a gaps:** `GC2a` has no gap marks. Choice: no unit is taken from a locus where `ZL3b` or
  `IT2a` marks a drawing gap. Its tokens stay in the strata.
* **Position third:** word `i` (from 0) of `n` kept words is in third `min(2, 3i // (n-1))`, from
  T1607's rightwardness `i / (n-1)`.
* **Stratum:** twin x page x third. It holds all tokens of that twin there, in units or not.

## Statistic

* Agreement: both words take the A form (ch, o, t) or both the B form (sh, qo, k).
* Statistic: observed agreements minus expected, the three pairs pooled. Excess share is that over the
  number of units.
* Expected and p: 10,000 permutations of the second word's form within its stratum. The first word
  keeps its observed form. `random.Random(1693)`. p = (1 + permutations with at least the observed
  agreements) / 10,001, one-sided. Expected is the mean over the permutations.
* Each stratum's sum is drawn from its exact hypergeometric law, which is the law a shuffle of its
  forms gives, as in T1652.

## Power forecast (from counts alone, before any agreement)

* A copy redeals the forms within each stratum, keeping each stratum's number of A tokens. Then, in
  reading order, each unit's second word takes the first word's form with probability `c`. A change
  carries into the next unit of a chain.
* `c` is found by bisection (20 steps, the same random draws at every step) so that the mean excess
  share over 200 copies is .03. Choice: ".03" is a share of units, and the excess is the statistic's
  own, against the copy's margins.
* 1,000 new copies. Choice: each copy's p comes from the exact mean and variance of the permutation
  distribution (`z` with a continuity correction, p below .01 when `z > 2.3263`), which saves 10,000
  permutations per copy.
* At least 970 of the 1,000 must give p below .01. Else: **control-failed**, the manuscript is not
  scored, and the `c` that would give 970 is reported with its excess share.
* Also from counts alone: 1,000 copies with `c = 0`, and the share of them with p below .01 and below
  .05. The second word alone is permuted while a word can be second in one unit and first in the
  next, so the error rate is checked here rather than assumed. Reported, not deciding.

## Controls (scored first)

* **Positive:** 20 planted copies at the same `c`, new seeds, each with 10,000 permutations. At least
  18 must give p below .01. Else **control-failed**, and the manuscript is not scored.
* **Unplanted null arm:** 20 copies with `c = 0`, reported beside it. Not deciding.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` alone. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed:** the forecast or the positive control missed.
2. **supported** (the hand repeats the form just written): p below .01.
3. **refuted:** p above .05.
4. **mixed:** otherwise.

No bar changes after a value is seen. A bug, a hash mismatch or a difference between two runs stops
the task.

## Reported, not deciding

* The same statistic for distance 1, 2 and 3 on the line and across a line break, per pair and pooled,
  for all pages and for Currier A and B. Distance is in written words, with no drawing gap anywhere
  between. A line break joins the last word of a line to the first word of the next line of the same
  paragraph (same page, next locus, no paragraph end between). Each cell has its own 10,000
  permutations.
* Choice, added here: the distance 1 statistic with both words mid-line (neither first nor last),
  since thirds do not hold a line's first or last place apart.
* `GC2a`, all of the above.

## Committed before agreement

`counts_<file>.json` holds, per twin, its mid-line token counts and the number of units in which it
is the first or the second word, plus unit totals. It holds no count of either form inside a stratum.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1693.py check <dl>
python3.14 -B -s scripts/t1693.py counts   <file> <dl>
python3.14 -B -s scripts/t1693.py forecast <file> <dl>
python3.14 -B -s scripts/t1693.py control  <file> <dl>
python3.14 -B -s scripts/t1693.py score    <file> <dl>
bash scripts/t1693_repeat.sh <dl> <scratch>
```

The plan, then counts with forecast, then control, then score are committed in that order. Then all are
made again under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`.
