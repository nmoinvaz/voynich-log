# T1690 plan: does a page that writes longer e runs also write longer i runs?

Issue #1293. A new test, not a recount. T1679 (recounted in T1687) found that pages lean to longer or
shorter runs of `e` and of `i` with the word held fixed. This asks whether the two leans are one
stroke-count habit or two. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1679's plan, script and report: mean z² per class and Currier language, and its signed correlations
  of the `e` and `i` page scores with T1663's twin score (+.25 and +.42 in `IT2a`). Those share tokens
  with T1663. They could reflect one page property behind both classes.
* T1679's score files hold a z per page and class. They were not read, and no relation between the two
  classes has been computed from them or from any file.
* T1680's plan and script (the planted lean) and its refuted verdict, from the handover note.
* Nothing of T1690's own: no page count, token count or copy. `scripts/t1690.py` has run only its
  self-test, on made-up data and the twin lists.

## Inputs

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1679/t1639_pairs.md` | twin lists | `c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e` |
| `scripts/t1679.py` | twins and cells | `3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1` |
| `scripts/t1663.py` | loader, strata, z, redeal | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `results/t1679/score_IT2a.json` | check of the page z | `69d55d1120d716540f72fdcfd5ac7275179d9b7cf50a6edca3cc52c454b21244` |
| `results/t1679/score_GC2a.json` | check of the page z | `be5c4c1b39c0dba6582bbabe62556341abe188f66a45d66dc7534eaadf1a4443` |

No solver is run. `solver/` on origin/main is at 73d38a1c.

## Units

`scripts/t1690.py` calls `scripts/t1679.py` (not T1687's script), so the loader, twins, token rule and
strata are T1679's, listed in [its plan](../t1679/plan.md). In short:

* Mid-line words that are a side of a twin: 12 `e` and 8 `i` twins per file. The longer form is A.
* Stratum: Currier language x class x twin x fifth of the line.
* Cell: a page and a class. `V` is summed over the cell's strata.
* **Token in both classes.** The issue counts such a token in the class with fewer tokens. No word is
  in a twin of both classes (T1679's loader stops if one is), so no token is affected. The count is
  reported in `cells_<file>.json`. A word with both kinds of run, such as `cheaiin`, is in at most one
  class's twin and counts only there.

## Page scores and statistic

* Page score per class: `z = (O - E) / sqrt(V)`, T1679's signed score. Positive means longer runs.
* A page enters when `V` is at least 2 in both classes. T1679 kept cells at 1; the z of a cell does not
  change with the floor, and the score phase checks it against T1679's committed value.
* Statistic: the Pearson correlation `r` of the two scores across entered pages, both languages
  pooled.

## Null

10,000 permutations, `random.Random(1690)`. Choice: "permutations of page labels" is read as moving
page scores among pages, not moving tokens. Within each group of Currier language x section (`$L`,
`$I`; a missing value is `?`), the `e` scores are shuffled, and the `i` scores are shuffled by a draw
of their own. A page alone in its group does not move. p = (1 + permutations with `r` at or above the
observed, 1e-9 slack) / 10,001, one-sided. "p below .01" means at most 99 at or above.

A difference in mean leans between groups stays in every permutation. So the test asks about the
relation within a language and section.

## Planted copies

A copy keeps every stratum's `N` and `K` and redeals the longer-form labels, with each token's odds
multiplied by `exp(theta)` of its page.

* **Planted:** one `theta` per page, normal with mean 0 and SD .6, used for both classes. Choice: T1680
  read the same wording this way. T1663 and T1679 used +.6 or -.6 by a coin.
* **Unplanted:** every `theta` is 0 (T1663's redeal).
* The draw is by independent tokens, rejected until the total is `K`. The odds are first scaled by one
  factor per stratum so that `K` is the expected total. That leaves the conditional distribution as it
  is and keeps rejections few.

## Gates, in order

1. **Cells**: token counts and `V` per page and class are committed (`cells_<file>.json`). The file
   holds no `E`, `K` or `O`.
2. **Forecast**, from counts alone: 1,000 planted copies (choice), `random.Random(16901)`. At least 970
   must have p below .01. Else stop: **control-failed**. Committed before any correlation of the
   manuscript.
3. **Positive control**: 20 planted copies, `random.Random(16902)` (choice). At least 18 must have p
   below .01. Else **control-failed**, and the manuscript is not scored. Committed before the score.
4. **Unplanted null arm**, beside the control, not deciding: 20 copies, `random.Random(16903)`. About
   .2 of 20 are expected below .01.
5. **Both arm**, not deciding (added here): 200 copies with the shared lean plus a lean of SD .6 of
   each class's own, `random.Random(16904)`. It says how often the shared part is still seen when the
   classes also lean apart, as T1679's large per-class leans allow.

`GC2a` runs the same gates. A `GC2a` miss only drops `GC2a`. An `IT2a` miss stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (one stroke-count habit): p < .01.
3. **refuted**: p > .05.
4. **mixed**: otherwise.

**undecided**: a bug, a hash mismatch, a page z that differs from T1679's, or a difference between two
runs. The task stops. No bar changes after a value is seen.

## Reported, not deciding

* `r`, its p and the permutations' mean for each Currier language, from the same seed applied to that
  language's pages.
* The share of pages whose two scores have one sign, over all pages and per language, with the share
  the permutations give and a one-sided p.
* `GC2a`, the whole score.

## What the statistic cannot tell apart

* A writer's habit from a transcriber's. Runs are counted by eye, and a faint or crowded page may be
  read short or long in both classes. That would look like one stroke-count habit.
* A stroke-count habit from any other page property that moves both, such as hand, quire, layout or
  neighboring words. Only language and section are held.
* A negative or small shared part from none. A "refuted" verdict rules out, with the forecast's power,
  a shared lean of SD .6 that is the only lean. It does not rule out a shared part beside larger
  separate leans; the both arm shows that power.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1690.py check
bash scripts/t1690_phase.sh cells <dl>
bash scripts/t1690_phase.sh forecast <dl>
bash scripts/t1690_phase.sh control <dl>
bash scripts/t1690_phase.sh score <dl>
bash scripts/t1690_repeat.sh <dl> <scratch>
```

Each of cells, forecast, control and score is committed before the next runs. Then all are made again
under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`.
