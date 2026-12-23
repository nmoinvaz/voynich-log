# T1701: does the page lean carry across the page turn?

**Verdict: supported.** In `IT2a`, pooled over five choices, consecutive pages correlate more than
pages 3 or more apart in the same quire and language: `D` = .320, and none of 10,000 page shuffles
reaches it (`p` = .0001). This is a Currier B result. Currier A has too few pairs to test.

Method: [plan.md](plan.md), pushed before any value it judges.

![Consecutive minus far correlation per class and pooled](score.svg)

## Deciding values

| Value | `IT2a` | Bar | `GC2a` (exploratory) |
|---|---|---|---|
| Forecast, planted copies with `p` < .01 | 1,000 of 1,000 | at least 970 | 1,000 of 1,000 |
| Positive control, planted copies with `p` < .01 | 20 of 20 | at least 18 | 20 of 20 |
| Pooled `r`, consecutive pairs | .459 | | .479 |
| Pooled `r`, far pairs | .139 | | .150 |
| `D` | .320 | | .328 |
| `p` | .0001 | supported under .01, refuted over .05 | .0001 |

The unplanted null arm (not deciding) gave 0 of 20 copies with `p` < .01 in both files. It gave 0 of
20 with `p` < .05 in `IT2a` and 1 of 20 in `GC2a`.

## Per class (not deciding)

| Class | Pairs, consecutive / far | `r` consecutive | `r` far | `D_c` | `p` | Null, middle 95% | `GC2a` `D_c` (`p`) |
|---|---|---|---|---|---|---|---|
| ch/sh | 47 / 360 | .521 | .224 | .297 | .0074 | -.244 to .238 | .275 (.0163) |
| o/qo | 45 / 369 | .457 | .196 | .261 | .0166 | -.249 to .241 | .299 (.0089) |
| t/k | 45 / 371 | .415 | .077 | .338 | .0159 | -.197 to .317 | .314 (.0084) |
| `e` runs | 39 / 346 | .346 | .211 | .135 | .139 | -.272 to .258 | .137 (.129) |
| `i` runs | 33 / 275 | .571 | -.057 | .629 | .0003 | -.315 to .371 | .651 (.0001) |

## Same leaf against facing pages (not deciding)

| Consecutive pairs | `IT2a` pairs | `IT2a` `D` (`p`) | `GC2a` pairs | `GC2a` `D` (`p`) |
|---|---|---|---|---|
| Same leaf, recto then verso | 103 | .365 (.0001) | 109 | .400 (.0001) |
| Facing, verso then recto | 96 | .271 (.0062) | 96 | .251 (.0082) |
| Same leaf minus facing | | .095 | | .149 |

Facing pages carry it too, so it is not only the two sides of one leaf.

## By Currier language (not deciding)

| Language | `IT2a` pairs | `IT2a` `D` (`p`) | `GC2a` pairs | `GC2a` `D` (`p`) |
|---|---|---|---|---|
| A, ch/sh only | 5 | -.935 (.89) | 4 | -1.101 (.93) |
| B | 204 | .328 (.0001) | 208 | .347 (.0001) |

## Other readings (not deciding)

| Reading | `IT2a` `D` (`p`) | `GC2a` `D` (`p`) |
|---|---|---|
| Section and hand also held | .316 (.0005) | .373 (.0001) |
| Pairs fixed, scores move among scored pages | .320 (.0002) | .328 (.0001) |

With section and hand held, the far-pair `r` falls from .139 to -.064 and `D` stays.

## What this does not show

* A sitting that ran past the page turn, as against subject, exemplar or ink that changes page by
  page inside a quire. None of these is in the strata.
* A lean as strong as the plant's. The observed `D` of .320 sits low among the 1,000 planted copies,
  whose median is .516 and range .256 to .783.
* Five independent witnesses. 58% of `IT2a` twin tokens enter two or more classes. The null keeps
  that tie, since one page order serves every class. The forecast planted the classes apart, so it
  may overstate power.
* A writer's habit as against a transcriber's, mostly for run lengths, which are read by eye. `GC2a`,
  another transcriber, agrees.

## Code fix after the control

The first score run exited 1 on both files with `ValueError: no class has a defined correlation`.
A breakdown of the page-turn pairs that are neither same leaf nor facing has 4 ch/sh pairs in `IT2a`
and 3 in `GC2a`. Some shuffles leave it no class with 3 pairs.

Fix, commit `d7a7ec31`: in breakdowns only, `judge()` drops the shuffles that leave no class defined
and records how many it kept. It was made after the forecast and the positive control, and before
any score was printed or written. The failed run had computed the pooled result in memory without
showing it. The deciding null, statistic, bar and seed did not change.

Breakdowns that kept fewer than 10,000 shuffles. Their `p` is over the kept ones only.

| Breakdown | `IT2a` kept | `GC2a` kept |
|---|---|---|
| Neither same leaf nor facing | 6,689 | 5,988 |
| Currier A, all pairs | 6,352 | 6,769 |
| Currier A, same leaf | not scored | 568 |

## Where the script left the plan

* It also scores the pairs that are neither same leaf nor facing, which the plan does not list.
* A Currier A same-leaf or facing list with under 3 pairs in every class is left out. The plan says it
  gets its counts.
* The same-leaf minus facing difference is worked out here from the two rows.

None of these touches the verdict.

## Commands and exit codes

One process per file, `IT2a` and `GC2a`. `<dl>` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1701_run.py check` | 0 |
| `bash scripts/t1701_phase.sh cells <dl>` | 0, 0 |
| `bash scripts/t1701_phase.sh forecast <dl>` | 0, 0 |
| `bash scripts/t1701_phase.sh control <dl>` | 0, 0 |
| `bash scripts/t1701_phase.sh pages <dl>` | 0, 0 |
| `bash scripts/t1701_phase.sh score <dl>`, before the fix | 1, 1 |
| `bash scripts/t1701_phase.sh score <dl>`, at `d7a7ec31` | 0, 0 |
| `bash scripts/t1701_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1701_graph.py` | 0 |

The repeat remade cells, forecast, controls, page scores and scores under `PYTHONHASHSEED=1`, at
`d7a7ec31`. All ten JSON files are byte-identical to the committed ones.
