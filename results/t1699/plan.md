# T1699 plan: do twin forms agree along a stretch of the line?

Issue #1303. A new test, not a recount. No decoding: word forms and their places are counted.

Written 2026-12-23 13:20 PST and pushed before any count of units on `ZL3b` and before any agreement
on it. "Choice" marks a step the issue leaves open.

## What has been seen

* T1693 read `IT2a` and `GC2a` for the same twins: excess agreement at distances 1, 2 and 3, per pair
  and per Currier language. Distances 2 and 3 are where this question came from.
* `ZL3b` is another transcription of the same pages. It is not independent data: a pass here says the
  pattern survives the transcription, not that it was found twice.
* `ZL3b` twin lists and their mid-line type counts, committed by T1607.
* `scripts/t1699.py check` passed before this plan was committed: toy data, the loader and twin lists
  against T1607's on all three files, and T1693's `IT2a` distance 1 to 3 counts, agreements, means
  and spreads, which are already committed values. It counted no unit and no agreement on `ZL3b`.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/ZL3b-n.txt` | decides | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `dl/ivtff/IT2a-n.txt` | reported | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | reported | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `scripts/t1693.py` | loader, twins, moments | `f9238bc77242134b63ed18ca16138a468c8654f9ae9473fd5c1f60a676b9ad14` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | v101 table | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `results/t442/t442b_tables.json` | v101 to EVA | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

## Units

* **Loader:** T1607's, as T1693 has it: `P*` loci with locators `@` and `+`, words with `?` or `!`
  dropped, lines with 4 or more words kept. `ZL3b` and `IT2a` carry their own drawing gaps. `GC2a` is
  rendered to EVA and gives no unit from a locus where `ZL3b` or `IT2a` marks a gap.
* **Twins:** T1607's rule, listed per file from mid-line type counts, each form 30 or more.
* **Distance:** in written words. No drawing gap anywhere between. Choice: a dropped word in between is
  allowed and counts toward the distance; a dropped word is never in a unit. The first and last word
  of a line count.
* **Deciding units:** two words of one paragraph line, 2, 3 or 4 apart, that are tokens of two
  **different twins** of the same pair. Choice: "of different word types" is read as in T1693. Two
  words of one twin (`chedy ... shedy`) are left out whatever their forms. Leaving out only identical
  words would drop agreements and keep disagreements, since the filter would read the form being
  tested.
* A word in two pairs has one form per pair and counts once in each pair its partner shares.
* **Position third:** word `i` (from 0) of `n` kept words is in third `min(2, 3i // (n-1))`.
* **Stratum:** twin x page x third. It holds all tokens of that twin there, in units or not.

## Statistic (deciding)

* Agreement: both words take the A form (ch, o, t) or both the B form (sh, qo, k).
* Statistic: observed agreements minus expected, the three pairs and three distances pooled.
* Expected and p: 10,000 permutations of the second word's form within its stratum. The first word of
  each unit keeps its observed form. `random.Random(1699)`. p = (1 + permutations with at least the
  observed agreements) / 10,001, one-sided. Expected is the mean over the permutations.
* A word can be second in up to three units (one per distance). One permuted form answers all of them.
  Each stratum's summed contribution is drawn from its exact law, which is the law a shuffle of its
  forms gives.

## Planted line state

Choice: a copy redeals the forms within each stratum, keeping each stratum's number of A forms. Each
line x pair draws one lean from a normal law with mean 0 and SD .6 in log-odds. Within a stratum the
set of A forms is drawn with probability in proportion to the product of exp(lean) over its members
(conditional Bernoulli, exact). A stratum whose tokens share one line gets an even shuffle. The page,
place and twin shares are those of the manuscript; only the line's lean is added. With SD 0 this is a
plain redeal.

## Power forecast (from counts alone, before any agreement)

* 1,000 copies at SD .6. Choice: each copy's p comes from the exact mean and variance of the
  permutation law (`z` with a continuity correction, p below .01 when `z > 2.3263`), which saves
  10,000 permutations per copy.
* At least 970 must give p below .01. Else **control-failed**: nothing more is run on that file, and
  the SD that would give 970 is reported (bisection between .6 and 6, same draws at every step).
* Also from counts alone: 1,000 copies at SD 0, with the shares having p below .01 and below .05. A
  word can be first in one unit and second in another while only second words are permuted, so the
  error rate is checked rather than assumed. Reported, not deciding.

## Controls (scored first)

* **Positive:** 20 planted copies at SD .6, new seeds, each with 10,000 permutations. At least 18 must
  give p below .01. Else **control-failed**, and the manuscript is not scored.
* **Unplanted null arm:** 20 copies at SD 0, run beside it. Not deciding.

`IT2a` and `GC2a` run the same forecast and control. A failure there drops that file alone. A `ZL3b`
failure stops all three.

## Decision, from `ZL3b` only

1. **control-failed:** the forecast or the positive control missed.
2. **supported** (a state along the line): p below .01.
3. **refuted:** p above .05.
4. **mixed:** otherwise.

**Abstain:** no verdict is given if a hash differs, a bug is found or two runs differ. The task stops
and reports it. No bar changes after a value is seen.

"Supported" would mean more agreement than page, third and twin give. It would not by itself tell a
line state from drift finer than a third; the adjacent-line figure below bears on that without
deciding it.

## Reported, not deciding

* The exact tail of the deciding permutation law (strata convolved, no seed). If it falls on the other
  side of a bar from the seed 1699 p, the verdict stays with seed 1699 and both are stated.
* The same statistic for each distance 1 to 6, for 2 to 4 pooled and for adjacent lines; per pair and
  pooled; all pages, Currier A and Currier B. Each cell has its own 10,000 permutations.
* **Adjacent lines** (the issue's comparison): the word at written index `i` of a line and the word at
  index `i` of the next line of the same paragraph (same page, next locus, no paragraph end between),
  two different twins of one pair.
* **Last glyph held:** Choice: for each distance `d`, strata are split further by the last glyph of the
  word `d` places before the token, which is the first word's last glyph when the token is second in a
  unit. Glyphs as in T1607 (`cth ckh cph cfh ch sh`, one `@nnn;`, or one character). Shown per
  distance. A second word has a different first word at each distance, so the 2 to 4 figure is the sum
  over the three distances of observed minus exact mean, with no p.
* `IT2a` and `GC2a`, all of the above.

## Committed before agreement

`counts_<file>.json` holds the twins with their mid-line type counts, and unit totals per distance,
pair and Currier language. It holds no count of either form inside a stratum.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1699.py check <dl>
bash scripts/t1699_phase.sh <dl> counts forecast
bash scripts/t1699_phase.sh <dl> control
bash scripts/t1699_phase.sh <dl> score
bash scripts/t1699_repeat.sh <dl> <scratch>
```

The plan, then counts with forecast, then control, then score are committed in that order. Then all are
made again under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`.
