# T1674 plan: does the twin lean run on from one page to the next?

Issue #1277. A new test, not a recount. T1663 found that each page leans to one twin form (ch/sh,
o/qo, t/k) with the word held fixed, and T1669 that the lean survives the neighboring glyphs. This
test asks whether consecutive pages of a quire share the lean more than pages further apart. No
decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1663's committed `score_IT2a.json` holds per-page, per-pair `z` for `IT2a` (strata by Currier
  language only), and T1669 has seen per-page `z` for `ZL3b`. No statistic over page order has been
  computed for either, and no page score with section and hand strata has been written out.
* Before this plan: the page headers' quire, sheet and language counts, and `t1674.py check`, which
  uses made-up data only.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/ZL3b-n.txt` | exploratory | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t1607/pairs.json` | twin lists (`GC2a`'s, as in T1663) | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1663.py` | loader, strata, cells | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1600.py` | T1607's loader | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |

## Quire map

The `$Q` (quire) and `$B` (sheet in the quire) fields of each file's own page headers, the map T465
and T1286 used. Folio order is the order of pages in the file. The script stops unless folio numbers
rise within each quire. `tools/guide.py opening` covers quire 13 only and agrees with it there.

## Units

* Tokens, twins, strata and cells: `t1663.design_of` with `section_hand=True`, T1663's second reading.
  Mid-line twin tokens of paragraph lines; stratum = section (`$I`) x language (`$L`) x hand (`$H`)
  x pair x twin x fifth of the line.
* A page is an IVTFF page id. Foldout panels are separate pages.
* Page score: `z = sum (O - E) / sqrt(sum V)` over all the page's pair cells. Choice: T1663's floor
  of `V >= 2` per cell is dropped, since the issue sets its floor on the page's sum. The floored
  version is reported, not deciding.
* A page is scored if its summed `V` is at least 4.
* Currier language: `$L`. Choice: a missing value is its own group `?`, as in T1663.

## Pairs

* Distance is the difference of places among all pages of the quire in the file, scored or not.
  "3 pages apart" means a difference of 3 or more.
* Consecutive: difference 1, both pages scored and of the same language, earlier page first. Choice:
  an unscored or other-language page between two pages means they are not consecutive. Where leaves
  are lost, surviving neighbors count, as they face each other now.
* Far (the baseline): difference 3 or more, same quire and language, both scored.
* Same leaf: same folio number, recto then verso. Facing: different folio numbers, verso then recto.
  Choice: other consecutive pairs (panel to panel on one side of a foldout) stay in the main set and
  are in neither class.

## Statistic and null

* `D` = Pearson `r` of (earlier score, later score) over consecutive pairs minus `r` over far pairs.
  Both are pooled over quires.
* Null: 10,000 permutations from `random.Random(1674)`, one set per file and page list. Each shuffles
  the page scores among the scored pages of one quire and language. Pairs stay fixed.
* One-sided `p = (1 + permutations with D at or above the observed) / 10,001`, slack 1e-9. `p < .01`
  means at most 99 permutations reach the observed.

## Planted copies

A copy keeps every stratum's size and A count, and redeals the A labels with each token's odds
multiplied by `exp(t)`, `t` its page's planted log-odds (Fisher's noncentral hypergeometric). Along
each quire's pages in order, `t = .7 x previous + noise`. It uses no observed label.

* Choice: the issue's "SD .4" is the SD of the noise. The first page of a quire is drawn with SD
  `.4 / sqrt(1 - .49)` = .56, so every page has that SD.
* The other reading, `t` itself with SD .4 (noise SD .29), is run on 1,000 copies and reported, not
  deciding.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 planted copies, `random.Random(16741)` (choice). Each is
   scored and tested as the manuscript is. At least 970 must give `p < .01`. Else stop:
   **control-failed**. A copy's permutations stop at the 100th hit, which already fails it.
2. **Positive control**: 20 planted copies, `random.Random(16742)` (choice). At least 18 must give
   `p < .01`. Else **control-failed**, and the manuscript is not scored.
3. **Negative check**, reported, not a gate, since the issue fixes one arm: 200 copies in which pages
   lean but nothing runs on (`t` independent, SD .56), `random.Random(16743)`. Expected: `p < .01` in
   at most 6 of 200 and `p < .05` in at most 18 of 200. More would mean the test calls a lean that
   does not run on, and is then stated beside the verdict.

`ZL3b` runs the same gates. A `ZL3b` gate failure drops `ZL3b` from the score and leaves `IT2a`
alone. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (the lean runs on across the page turn): `p < .01`.
3. **refuted**: `p > .05`.
4. **mixed**: otherwise.

The rule has no undecided branch. A bug, a hash mismatch or a difference between two runs stops the
task. No bar changes after a value is seen.

## Reported, not deciding

* Same-leaf and facing consecutive pairs apart, each with its `r`, `D` against the far pairs and `p`
  from the same permutations. No test compares the two classes with each other.
* The same by Currier language, for consecutive and far pairs of that language.
* Alternative page orders, with their consecutive and far pairs rebuilt and the same permutations:
  * S90: each folded sheet (`$B`) written straight through. Pages of one sheet in current order make
    the consecutive pairs, so a first leaf's verso joins its partner leaf's recto. Pairs across two
    sheets are never consecutive, since the order of sheets is unknown. Far pairs take the sheets
    stacked by `$B`.
  * S150: Layfield and Davis's tables 14 and 15, which reorder the ten leaves of quire 13 (`M`).
  * S149 (quire marks) and S151 (pigment transfers) propose no page order, so they change no pair.
* `r` by distance 1 to 10 in pages, with the permutations' middle 95%. This is the graph.
* The floored page score (`V >= 2` cells only).

## What the statistic cannot tell apart

* A sitting that spans pages from anything else that changes slowly inside a quire and is not in the
  strata: a gradual habit, an exemplar, ink, or the illustrations' subject.
* Flat sheets from a bound book only weakly. Written straight through flat, a sheet's verso is
  followed by its partner leaf's recto, not by the facing page. The same-leaf, facing and S90 rows
  bear on it; none is deciding.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1674.py check
bash scripts/t1674_phase.sh cells    <dl>
bash scripts/t1674_phase.sh pairs    <dl>
bash scripts/t1674_phase.sh forecast <dl>
bash scripts/t1674_phase.sh control  <dl>
bash scripts/t1674_phase.sh pages    <dl>
bash scripts/t1674_phase.sh score    <dl>
bash scripts/t1674_repeat.sh <dl> <scratch>
```

Order of commits: plan; cells (counts and `V` only) and pair lists; forecast; control; page scores;
correlations. Then every output is made again under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and
compared with `cmp`.
