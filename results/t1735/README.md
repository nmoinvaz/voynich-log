# T1735: does a page's stroke lean grow with how hard the page is to read?

**Verdict: control-failed.** The power forecast missed its bar. A lean SD growing from .3 to .9 with
the share of uncertain readings reaches p < .01 in 12 of 1,000 copies, against a bar of 970. The
positive control was not run and the manuscript was not scored. Whether the lean tracks legibility
stays open.

No tested top SD reaches 970. Uncertain readings are rare (median 1.8% of a page's words), and the pages
with more twin tokens have fewer of them.

Issue #1341. Method and rule: [plan.md](plan.md), pushed before any value it judges. No decoding.

![Power against the growth of the lean](power.svg)

## Deciding values

| Step | Value | Bar | Result |
|---|---|---|---|
| Calibration: independent copies with p < .01 | 0 of 20 | at most 1 | pass |
| Forecast: copies growing .3 to .9 with p < .01 | 12 of 1,000 | 970 | **fail** |
| Positive control | not run | 18 of 20 | |
| Spearman rho of lean and share, p | not computed | < .01 supported, > .05 refuted | |

## Growth that would give 97%

None was found. The lowest share keeps SD .3.

| Top SD | Copies with p < .01, of 1,000 | From |
|---|---|---|
| .9 | 12 | planned growth |
| 2.3 | 217 | planned grid |
| 3.0 | 367 | planned grid |
| 5.0 | 724 | planned grid |
| 8.0 | 873 | planned grid |
| 12.0 | 921 | post-hoc |
| 16.0 | 934 | post-hoc |
| 32.0 | 882 | post-hoc |

## The counts

102 pages have at least 10 twin tokens (5,472 tokens). All have ZL3b paragraph words.

| Share of uncertain words | Value |
|---|---|
| lowest | 0 (8 pages) |
| lower quartile | .010 |
| median | .018 |
| upper quartile | .027 |
| highest | .113 |

The growth is linear from the lowest share to the highest, so the median page gets an SD of only .39.

## Page size works against the test

Twin tokens per page and uncertain share have rank correlation -.23 (permuted within language,
one-sided p .988). A page with more tokens shows a larger `|z|` under the same page lean. So a lean
that ignores legibility gives a negative rho, not zero.

| Made-up copies, of 1,000 | p < .01 | p > .05 | Median rho |
|---|---|---|---|
| independent of legibility, SD .6 | 0 | 998 | -.100 |
| growing .3 to .9, one lean per page | 12 | 915 | .017 |
| growing .3 to .9, one lean per page and class | 11 | 940 | .013 |

Had the manuscript been scored, a real growth of the planned size would have been called **refuted**
in about 92% of cases. The gate stopped that.

## Commands

Python 3.14.10, standard library, one process at `nice -n 10`.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1735.py check` | 0 |
| `bash scripts/t1735_phase.sh counts <dl>` | 0 |
| `bash scripts/t1735_phase.sh calibration <dl>` | 0 |
| `bash scripts/t1735_phase.sh forecast <dl>` | 0 |
| `bash scripts/t1735_phase.sh size <dl>` | 0 |
| `python3.14 -B -s scripts/t1735_beyond.py <dl>` (hash seed 0) | 0 |
| `python3.14 -B -s scripts/t1735_graph.py` | 0 |
| `bash scripts/t1735_repeat.sh <dl> <scratch>` | 0 |

The repeat remade counts, calibration, forecast and size under hash seeds 1 to 4. `t1735_beyond.py`
was run again under the same four seeds into `<scratch>`. All 20 comparisons are byte-identical.

## What the plan got wrong

* **The grid was too short, and power is not monotone.** It stopped at top SD 8 and assumed power
  rises with SD. Power peaks near 934 and falls at 32. The three points past 8 were added after the
  forecast was seen. They are not deciding, and neither reading changes the verdict.
* **The size arm.** The plan says both that nothing further runs after a missed gate and that the size
  copies run if the calibration passes. They were run, as they touch no manuscript value.
* **The null is off center.** The plan did not foresee that page size and share run against each
  other. The calibration showed it (median rho -.12, all 20 copies above .05), but its bar only
  counts false positives.

## Limits

* The verdict says nothing about the hypothesis, either way.
* The plant gives one normal lean per page with SD linear in the share. A step at a high share, or a
  lean confined to a few badly faded pages, was not tried.
* A new test would need to hold page size fixed, for example by permuting the share only among pages
  of like token counts. It would also need a legibility measure with more spread. Neither was run.

## Files

| File | Holds |
|---|---|
| `counts.json` | per page: twin tokens, ZL3b words and uncertain words by mark |
| `calibration.json` | 20 independent copies |
| `forecast.json` | power from counts alone, and the growth search |
| `size.json` | 1,000 independent copies |
| `beyond.json` | post-hoc: power past the grid, page size against share |
| `power.svg` | the power curve |
