# T1797 graded: which planted models give the observed between-page gap? (exploratory, post hoc)

Command: `uv run --no-project --with numpy --with pandas --python 3.14 python -B scripts/t1797_graded.py <voynich-research checkout> [ARM...]`, exit 0. The observed values are T1797's (`results/t1797/result.csv`), known before this was run. Arms, layout and keys as `scripts/alpha_page_forecast.py`, keys seeded as T1797 seeds them, seeds 200 to 399 (generator: its 40 text blocks). A drifting habit keeps each of its page's 3 favored openings at the next page with probability `keep` and otherwise picks a new one; a share `q` of heads come from the favored openings.

| arm | runs | gap >= ZL3b's (.0219) | D >= ZL3b's (.0169) | both >= IT2a's (.0213, .0174) |
|---|---:|---:|---:|---:|
| sorted list | 200 | 100% | 98% | 98% |
| 75% sorted | 200 | 52% | 72% | 52% |
| 50% sorted | 200 | 4% | 17% | 4% |
| 25% sorted | 200 | 0% | 2% | 0% |
| page habit, independent pages, q .5 | 200 | 0% | 0% | 0% |
| drifting habit, keep .67, q .5 | 200 | 99% | 100% | 100% |
| drifting habit, keep .8, q .3 | 200 | 12% | 44% | 14% |
| drifting habit, keep .9, q .5 | 200 | 86% | 90% | 86% |
| no-message generator | 40 | 0% | 2% | 0% |

The observed gap rules out a habit kept page by page with no carry-over, and a generator, but a head-writing habit that drifts from page to page gives it as readily as a sorted list. T1797 had no drifting-habit arm, and its line-2 placebo cancels only drift shared by all lines. The between-page gap cannot separate an alphabetical list from a drifting head habit, and drift between neighboring pages is already established in the manuscript (T1736, T1752, T1790).
