# T1714: does the page lean fade with page distance?

**Verdict: control-failed.** The power forecast missed. At T1701's lag of .459, 390 of 1,000 planted
copies reach `p` < .01 in `IT2a`, against a bar of 970. A lag of .74 would give 97%.

So the question is not answered, either way. No `r(d)` of the manuscript was computed. The positive
control and the null arm were not run, since the forecast gates them.

Method: [plan.md](plan.md), pushed before any value it judges.

![Share of planted copies passing, by planted lag-1 correlation](power.svg)

## Deciding values

| Value | `IT2a` | Bar | `GC2a` (exploratory) |
|---|---|---|---|
| Forecast, planted copies with `p` < .01 at lag .459 | 390 of 1,000 | at least 970 | 384 of 1,000 |
| Positive control | not run | at least 18 of 20 | not run |
| `D2` and its `p` | not computed | supported under .01, refuted over .05 | not computed |
| Lag-1 that gives 97% (for the report) | .74 (973 of 1,000) | | .72 (970 of 1,000) |

## Pairs by distance

Pairs with both pages scored, in one quire and Currier language. Committed before the forecast.

| `IT2a` distance | ch/sh | o/qo | t/k | `e` runs | `i` runs |
|---|---|---|---|---|---|
| 1 | 47 | 45 | 45 | 39 | 33 |
| 2 | 40 | 42 | 43 | 37 | 31 |
| 3 | 39 | 39 | 38 | 36 | 28 |
| 4 | 36 | 37 | 38 | 33 | 27 |
| 5 | 34 | 34 | 34 | 31 | 26 |
| 6 | 32 | 31 | 31 | 30 | 24 |
| far, 4 or more | 321 | 330 | 333 | 310 | 247 |
| 2, same sheet | 7 | 6 | 7 | 4 | 5 |
| 2, different sheets | 33 | 36 | 36 | 33 | 26 |

`GC2a`'s counts are in [cells_GC2a.json](cells_GC2a.json).

## What the planted copies show

Medians over the 1,000 `IT2a` copies at lag .459, pooled over classes:

| Planted pages | Median `r` |
|---|---|
| 1 apart | .336 |
| 2 apart | .120 |
| 4 or more apart | -.031 |
| `D2`, 2 apart minus far | .144 |

A first-order chain leaves about the square of its lag at distance two. About 40 pairs a class is too
few to tell that from nothing at `p` < .01.

The plant is not weaker than the manuscript at distance one. T1701 measured .320 between consecutive
and far pages (3 or more apart). The planted medians, 1 apart minus far, give about .37.

## Other readings of the rule (not deciding)

Each also misses the bar, so the verdict does not turn on the reading.

| Reading | `IT2a` copies with `p` < .01 |
|---|---|
| Lag .459 on the planted log-odds, lean SD .840 (the plan's) | 390 of 1,000 |
| Lag raised until planted scores show `r(1)` near .459 (lag .60 to .62) | 163 to 168 of 200 |
| Noise SD .6, so lean SD .675, at lag .459 | 74 of 200 |

## Search for the 97% lag

.48 upward by .02, 200 copies each, and 1,000 once a step passed 194.

| File | Lag | 200 copies | 1,000 copies |
|---|---|---|---|
| `IT2a` | .72 | 195 | 962 |
| `IT2a` | .74 | 197 | 973 |
| `GC2a` | .70 | 196 | 953 |
| `GC2a` | .72 | 194 | 970 |

Every step is in [search_IT2a.json](search_IT2a.json) and [search_GC2a.json](search_GC2a.json). The
200-copy screen is noisy, so read the lag as good to about .02.

## What the plan got wrong

Nothing found. One limit is worth stating: the plant has no quire-wide shared level, only the chain.

## Commands and exit codes

One process per file, `IT2a` and `GC2a`. `<dl>` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1714_run.py check` | 0 |
| `bash scripts/t1714_phase.sh cells <dl>` | 0, 0 |
| `bash scripts/t1714_phase.sh forecast <dl>` | 0, 0 |
| `bash scripts/t1714_phase.sh search <dl>` | 0, 0 |
| `bash scripts/t1714_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1714_graph.py` | 0 |

The repeat remade cells, forecast and search under `PYTHONHASHSEED=1`. All six JSON files are byte-identical to the committed ones.
