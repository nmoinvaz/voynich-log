# T1655 plan: does the line drift differ between rectos and versos, powered?

Issue #1258. A new test, not a recount. It is T1634 with a larger planted difference and a wider refuted
band. GC2a decides. IT2a is exploratory. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

- T1607 and T1600: D over all paragraph lines, and by Currier language and hand. No D by side.
- T1634: the pages by side, the twin pair lists, and its two control arms on shuffled copies. No D by side
  on the real text of GC2a or IT2a.
- This task, before this plan: nothing on any text. Only the forecast below, from T1634's control.

## What stays as T1634

[results/t1634/plan.md](../t1634/plan.md) holds for the loader, the pages, the committed twin pair lists
([pairs.md](../t1634/pairs.md)), the glyph weights, mid-line rightwardness, D, the statistic (D on versos
minus D on rectos, token-weighted over ch/sh, o/qo and t/k), the 1,000 page bootstraps within side and
their central 95%, the planted copies and their calibration, the bars and the seeds.
`scripts/t1655.py` imports `scripts/t1634.py` and calls its code. Nothing committed is edited.

## The two changes

| | T1634 | T1655 |
|---|---|---|
| planted arm, D rectos / versos | +.020 / +.050 | +.015 / +.055 |
| planted difference | .03 | .04 |
| refuted band | -.02 to +.02 | -.03 to +.03 |

The equal arm stays at +.035 on both sides.

Choice: the seeds stay T1634's (1634), since the issue names two changes. The equal arm therefore has
T1634's plant and seeds and is expected to repeat T1634's 20 of 20. It is not new evidence. The planted
copies use the same random streams as T1634's with a new p.

## Power forecast

Per copy, the chance that an arm does what its bar asks. Each must be at least .97.

| Arm | Event | Method | Forecast |
|---|---|---|---:|
| planted | interval excludes 0 | normal, SE = .019 / 1.96, mean .04 | .985 |
| equal | interval includes 0 | copy difference normal about 0 with T1634's equal-arm SD .0071, inside the half width .019 | .993 |

Both pass. `python3.14 -I -B scripts/t1655.py forecast` prints them.

### The equal arm has two readings

The issue says to forecast from the half width .019. For the planted arm that is the usual normal
approximation. For the equal arm the half width alone gives nothing: taking the interval's SE as the
copies' spread, the chance of including 0 is .950 for every half width. That is the interval's nominal
coverage. Under that reading no 95% interval could reach .97 and the task could never run.

Choice: the forecast compares the measured half width with the measured spread of T1634's equal copies.
The interval resamples pages. The copies hold the pages and words fixed and move only word order, so they
spread less than the interval assumes, and all 20 of T1634's included 0.

**Under the nominal reading the equal arm is at .950, under .97, and this task would end as
control-failed without a score.** The choice was made knowing T1634's control values and no value by side.

For the planted arm, the copies' own SD (.0108 in T1634) gives .974, which also passes.

At .97 per copy the chance of 18 or more of 20 is .98. At .95 it is .92.

## Controls (scored first)

| Arm | Planted D, rectos / versos | Bar |
|---|---|---|
| planted | +.015 / +.055 | interval excludes 0 in 18 or more of 20 copies |
| equal | +.035 / +.035 | interval includes 0 in 18 or more of 20 copies |

As in T1634, the control also fails if a side cannot reach its target at p = 1.

## Verdict (GC2a, all kept pages)

| Condition | Verdict |
|---|---|
| a glyph pair has fewer than 5 twin pairs | undecided (abstain) |
| a forecast arm under .97, or either control bar missed | control-failed |
| the interval excludes 0 | supported (the side matters) |
| it includes 0 and lies within -.03 and +.03, ends included | refuted |
| otherwise | mixed |

## Reported, not deciding

Each glyph pair's D on rectos and versos, the difference and its interval, for all pages and for Currier A
and B. T1634's code also lists each hand. The same for IT2a, which has no control and gives no verdict.

## Inputs

As in T1634's plan, with the same SHA-256 for GC2a, IT2a, the T442b table and the loaders. In addition:

| File | SHA-256 |
|---|---|
| `scripts/t1634.py` | `6cb9535419d2674c359a406ce9d21db4f2875274ffc4106b59af35195ac269b6` |
| `results/t1634/lists.json` | `2cb2d0b80a908feaaab6e3bb232233b04da97f08ea172aa882d917c38b71b510` |
| `results/t1634/control.json` | `06af59a81e0c60991bebe32203a3b232004c6f423111d78985c9ac3448a6baec` |

## Commands

Python 3.14, standard library, `nice -n 10`, one process. `<dl>` is the download folder.

```
python3.14 -I -B scripts/t1655.py check
python3.14 -I -B scripts/t1655.py forecast
python3.14 -I -B scripts/t1655.py control <dl>
python3.14 -I -B scripts/t1655.py score   <dl>
bash scripts/t1655_repeat.sh <dl> <scratch>
```

The control is committed before `score`. `score` is run twice and compared byte for byte, and again under
`PYTHONHASHSEED` 0 to 4. `control` is remade once under another seed.
