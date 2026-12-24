# T1715: does the next page start the way this page ended?

**Verdict: control-failed.** The power forecast missed its bar. With a planted chain of lag-1 .5
through the paragraphs, 265 of 1,000 `IT2a` copies gave p below .01, where 970 were needed. No lag-1
from .1 to .99 reaches 97%: the best was 38.5%, at .8. The positive control was not run and no lean of
the manuscript was compared.

This says nothing for or against the hypothesis. This design, on these counts, cannot be trusted to
see a run-on of the planned kind.

![Planted copies with p below .01 by lag-1 of the planted chain](power.svg)

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies with p < .01 | 265 of 1,000 | at least 970 | **no** |
| Lag-1 that gives 97% | none from .1 to .99 | | |
| Positive control: planted copies with p < .01 | not run | at least 18 of 20 | |
| p of C | not computed | < .01 supported, > .05 refuted | |

`GC2a` (exploratory) also missed: 249 of 1,000.

## Pair counts

| Step | `IT2a` | `GC2a` |
|---|---:|---:|
| Consecutive pages, same quire and language | 185 | 186 |
| First page has 2 or more paragraphs | 138 | 134 |
| Next page has a paragraph | 137 | 133 |
| Last paragraph of p has `V` of .5 or more | 115 | 125 |
| First paragraph of p too | 113 | 122 |
| First paragraph of p+1 too (kept pairs) | 109 | 118 |

`IT2a`'s kept pairs are 57 in Currier A and 52 in Currier B. A second, separate parse of the files
gave the same page, paragraph and pair numbers down to "next page has a paragraph".

## Power by lag-1

200 copies each, from counts alone. The peak is near .7 to .8. Near 1 the chain is almost constant,
so the first and last paragraphs of a page lean alike and there is nothing to tell apart.

| Lag-1 | `IT2a` with p < .01 | `GC2a` with p < .01 |
|---:|---:|---:|
| .1 | 4 | 4 |
| .2 | 15 | 12 |
| .3 | 27 | 18 |
| .4 | 34 | 31 |
| .5 | 61 | 48 |
| .6 | 54 | 64 |
| .7 | 62 | 80 |
| .8 | 77 | 66 |
| .85 | 52 | 56 |
| .9 | 49 | 49 |
| .95 | 19 | 27 |
| .99 | 4 | 6 |

## Other forecast readings (not deciding)

200 copies each. All use lag-1 .5.

| Reading | `IT2a` p < .01 | `IT2a` p < .05 | `GC2a` p < .01 | `GC2a` p < .05 |
|---|---:|---:|---:|---:|
| Step SD .6 (paragraph SD .69) | 49 | 109 | 74 | 122 |
| Each glyph pair on its own chain | 23 | 61 | 22 | 52 |
| Page held in the strata, as T1678 (33 and 29 pairs) | 8 | 35 | 5 | 32 |
| One lean per page (the other outcome) | 1 | 3 | 1 | 7 |

* **Neither reading of the strata passes.** Holding the page, as T1678 did, is weaker still. The
  verdict does not turn on that choice.
* If the three glyph pairs lean on their own, as T1680 suggests for page leans, power falls to about
  11%. The deciding plant is the kinder one.
* Under one lean per page, the swap null held its size.

## What is left open

* Whether writing ran on across the page turn at paragraph scale. It is neither shown nor ruled out.
* No paragraph's observed `z` was computed, written or printed. A later test can still fix its bar
  blind to them. It has seen the pair counts and these power values.
* T1701's page-level result stands on its own. This test does not add to it or take from it.

## Where the task or the plan was wrong

* **The issue's rule assumes some lag-1 gives 97%.** None does on these counts. The report gives the
  whole curve instead.
* **"Paragraph cells as T1678" cannot be taken whole.** T1678's strata hold the page, which removes
  the page's level and with it most of a run-on across pages. The plan left the page out of the
  stratum before any value, and forecast the other reading beside it.
* "Paragraph x twin, pooled over the three glyph pairs" was read as one value per paragraph.

No step of the plan had to change after it was pushed.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.14, standard library, `nice -n 10`, 2 processes, one per file.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1715_run.py check` (self-test) | 0138b054 | 0 |
| `bash scripts/t1715_phase.sh cells DL` | b452412c | 0, 0 |
| `bash scripts/t1715_phase.sh forecast DL` | 3a9f34b8 | 0, 0 |
| `bash scripts/t1715_phase.sh search DL` | this one | 0, 0 |
| `bash scripts/t1715_repeat.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1715_graph.py` | this one | 0 |

The `control` and `score` phases were not run. The repeat made the 6 JSON files again under
`PYTHONHASHSEED=1`, after a first run under 0. All were byte-identical to the committed files. See
[repeat.log](repeat.log).

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: kept pairs, with tokens and `V` of their paragraphs.
* `forecast_*.json`: the power gate and the other readings.
* `search_*.json`: power by lag-1.
* `power.svg`: the graph, from `scripts/t1715_graph.py`.
* `repeat.log`: the repeat's exit codes and comparisons.
