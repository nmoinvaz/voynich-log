# T1689 plan: does the run-length lean run on from one page to the next?

Issue #1292. A new test, not a recount. T1679 found that each page leans to longer or shorter `e` and
`i` runs with the word held fixed, and T1686 that page size does not explain it. This test asks
whether consecutive pages of a quire share that lean more than pages further apart. No decoding: word
forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1679's plan, script and report, including its group values. T1686's plan and report. Their page
  score files were hashed, not read.
* T1674's plan, script, forecast and pair counts (`IT2a` and `ZL3b`, glyph pairs, its own page set).
  Its forecast missed its bar at 937 of 1,000. That is known before this plan.
* T1686's report says 53 Currier B and 2 Currier A pages of `IT2a` reach summed `V` 4 with 4 full
  lines. The page set here is close to that, so low power is a real risk.
* No statistic over page order has been computed on any run-length score.
* `scripts/t1689.py` has run only its self-test, on made-up data.

## Inputs

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `scripts/t1679.py` | twins, cells, signed page score | `3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1` |
| `scripts/t1663.py` | loader, strata | checked by `t1679.py` |
| `results/t1679/cells_*.json`, `score_*.json` | committed cells and cell z | checked in the script |

No solver is run. `solver/` on origin/main is at 73d38a1c.

## Page score

* T1679's signed page score, `sum(O - E) / sqrt(sum V)` over the page's cells, both classes. `O` counts
  the longer forms of T1639's twins among mid-line tokens. Strata are Currier language x class x
  twin x fifth of the line, and a cell enters with `V` at least 1, all as T1679 decided it.
* A page is scored if its summed `V` over those cells is at least 4.
* The script stops unless the cells equal T1679's committed `cells_<file>.json` and the page scores
  equal those from its committed cell z, to 1e-9.
* Choice: T1674 split its strata also by section and hand, and dropped its cell floor. The issue names
  T1679's score, so both of T1679's rules are kept. The two other readings are reported.

## Quire map and pairs (T1674's)

* Quire: the `$Q` field of each file's own page headers. A page is an IVTFF page id. Foldout panels
  are separate pages. Folio order is the order of pages in the file, and the script stops unless folio
  numbers rise within each quire.
* Distance is the difference of places among all pages of the quire in the file, scored or not.
* Consecutive: difference 1, both pages scored and of the same Currier language (`$L`, a missing value
  being its own group `?`), earlier page first. An unscored or other-language page between two pages
  means they are not consecutive.
* Far (the baseline): difference 3 or more, same quire and language, both scored.
* Same leaf: same folio number, recto then verso. Facing: different folio numbers, verso then recto.
  Other consecutive pairs stay in the main set and are in neither class.

## Statistic and null

* `D` = Pearson `r` of (earlier score, later score) over consecutive pairs minus `r` over far pairs,
  both pooled over quires.
* Null: 10,000 permutations from `random.Random(1689)`, one set per file and page list. Each shuffles
  the page scores among the scored pages of one quire and language. Pairs stay fixed.
* One-sided `p = (1 + permutations with D at or above the observed) / 10,001`, slack 1e-9. `p < .01`
  means at most 99 permutations reach the observed.

## Planted copies

A copy keeps every stratum's size and longer-form count, and redeals the labels with each token's odds
multiplied by `exp(t)`, `t` its page's planted log-odds, the same for both classes. Along each quire's
pages in file order, `t = .7 x previous + noise`. It uses no observed label.

* Choice, as T1674: the issue's "SD .6" is the SD of the noise. A quire's first page is drawn with SD
  `.6 / sqrt(1 - .49)` = .84, so every page has that SD.
* The other reading, `t` itself with SD .6 (noise SD .43), is run on 1,000 copies and reported, not
  deciding. If the two readings fall on different sides of the bar, both are stated.

## Gates, in order

1. **Cells**: scored pages, their tokens and `V`, and the pair lists. No `O - E`. Committed first.
2. **Forecast**, from counts alone: 1,000 planted copies (choice), `random.Random(16891)`. At least
   970 must give `p < .01`. Else stop: **control-failed**. A copy's permutations stop at the 100th
   hit, which already fails it. Fewer than 3 consecutive or 3 far pairs also stops it.
3. **Positive control**: 20 planted copies, `random.Random(16892)`. At least 18 must give `p < .01`.
   Else **control-failed**, and the manuscript is not scored.
4. **Unplanted null arm**, beside the control, not deciding: 20 redeals with no lean at all,
   `random.Random(16893)`. The counts with `p < .01` and `p < .05` are reported.
5. **Page scores**, committed before any correlation of the manuscript.

Also not deciding, run with the forecast: 200 copies in which pages lean but nothing runs on (`t`
independent, SD .84, `random.Random(16895)`), and 1,000 run-on copies without the cell floor
(`random.Random(16896)`). Seed 16894 draws the marginal-SD reading.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` and leaves `IT2a` alone. An `IT2a`
failure stops both. The forecast and control come from one generator, so they are not two separate
checks.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (the lean runs on across the page turn): `p < .01`.
3. **refuted**: `p > .05`.
4. **mixed**: otherwise.

There is no undecided branch. A bug, a hash mismatch or a difference between two runs stops the task.
No bar changes after a value is seen.

## Reported, not deciding

* Same-leaf and facing consecutive pairs apart, each with its `r`, `D` against the far pairs and `p`
  from the same permutations. No test compares the two classes with each other.
* The same by Currier language. A list with fewer than 3 pairs gets its size only.
* `e` and `i` apart: the page score from that class's cells alone, its own summed `V` of 4 (choice),
  pairs and permutations.
* The section and hand strata, and the score without the cell floor.
* `r` by distance 1 to 10 in pages, with the permutations' middle 95%.
* `GC2a`, the whole score.

## What the statistic cannot tell apart

* A sitting that spans pages from anything else that changes slowly inside a quire and is not in the
  strata. The deciding strata hold only Currier language, so a change of section or hand inside a
  quire counts as a lean that runs on. The section and hand reading bears on it.
* A writer's habit from a transcriber's, since run lengths are stroke counts read by eye.
* A bound book from flat sheets, only weakly. The same-leaf and facing rows bear on it.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1689.py check
bash scripts/t1689_phase.sh cells    <dl>
bash scripts/t1689_phase.sh forecast <dl>
bash scripts/t1689_phase.sh control  <dl>
bash scripts/t1689_phase.sh pages    <dl>
bash scripts/t1689_phase.sh score    <dl>
bash scripts/t1689_repeat.sh <dl> <scratch>
```

Cells, forecast, control, page scores and score are each committed before the next runs. Then all are
made again under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`.
