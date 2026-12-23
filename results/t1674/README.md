# T1674: does the twin lean run on from one page to the next?

**Verdict: control-failed.** The power forecast missed its bar, so the manuscript was not scored.
The question stays open: these results say nothing about whether the lean runs on across a page turn.

## Deciding values

| Value | `IT2a` (deciding) | `ZL3b` (exploratory) | Bar | Result |
|---|---|---|---|---|
| Planted run-on copies with p < .01 | 937 of 1,000 | 933 of 1,000 | at least 970 | fail |
| Positive control, 20 copies | not run | not run | at least 18 | - |
| Consecutive minus far correlation | not computed | not computed | p < .01 or p > .05 | - |

The sampling error of 1,000 copies is about 0.8 points, so the 3.3-point miss is not an
unlucky seed. No page score, page correlation, same-leaf or facing row, language row, alternative page
order or distance profile was computed, and there is no graph.

## Reported, not deciding

| Forecast variant | `IT2a` | `ZL3b` |
|---|---|---|
| Run-on, noise SD .4: median difference in planted copies | .560 | .558 |
| Run-on, marginal SD .4: copies with p < .01, of 1,000 | 841 | 851 |
| Independent page leans: copies with p < .01, of 200 (at most 6 expected) | 0 | 4 |
| Independent page leans: copies with p < .05, of 200 (at most 18 expected) | 5 | 11 |

The issue's "SD .4" can mean the noise added at each page or the spread of the page leans. The plan
made the first reading deciding. The second also misses the bar, so the verdict is the same under both.

## Pages and pairs

| Count | `IT2a` | `ZL3b` |
|---|---|---|
| Pages scored (summed V at least 4) | 120 | 123 |
| Consecutive pairs | 80 | 79 |
| Far pairs | 504 | 515 |

| Consecutive pairs by class | `IT2a` A | `IT2a` B | `ZL3b` A | `ZL3b` B |
|---|---|---|---|---|
| Same leaf | 18 | 25 | 19 | 26 |
| Facing | 12 | 21 | 10 | 21 |
| Other | 3 | 1 | 2 | 1 |

The lists are in `pairs_IT2a.json` and `pairs_ZL3b.json`, the forecasts in `forecast_*.json`.

## Commands

Run from the repository root. `dl` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1674.py check` | 0 |
| `bash scripts/t1674_phase.sh cells dl` | 0, 0 |
| `bash scripts/t1674_phase.sh pairs dl` | 0, 0 |
| `bash scripts/t1674_phase.sh forecast dl` | 0, 0 |
| `bash scripts/t1674_repeat.sh dl <scratch>` | 0 |

The forecast exits 0 when its bar is missed; the failure is the `pass: false` field of its output.

The repeat remade the cells, pair lists and forecasts under `PYTHONHASHSEED` 0 to 4. All 30 files are
byte-identical to the committed ones, so no value depends on set order.

## Departures from the plan

- The `control`, `pages` and `score` phases were never run.
- `scripts/t1674_repeat.sh` was changed after the plan so that it remakes only the three phases that
  ran.
