# T1698: does the run-length choice build up through the paragraph?

Issue #1302. Plan: [plan.md](plan.md), committed before any value it judges.

## Verdict: control-failed

The forecast gate missed. Planted copies of GC2a with a +.07 build-up reached an interval above 0 in 52 of 60
(.867), and the plan needs at least 97%. The plan stops there. The positive control was not run, and no slope
of GC2a or IT2a was computed. The question is open: this design cannot see a build-up of +.07 per paragraph
reliably.

Size for 97%: a plant of **+.0757** per unit of `c` (the pooled copies' interval is about +/-.039 wide).
The mean planted slope came out +.0617 against the +.07 set (cause not examined), which is the real limit:
power needs the planted slope near 3.8 SE and it sits at 3.1 SE. If the SE scaled as one over the root of the
twin rows, reaching 97% at +.07 would take roughly 1.5 times the 6,361 rows. The page bootstrap makes that
rough, and GC2a has no more run-length rows to give.

## Deciding values

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Planted (+.07) copies with b_c interval above 0 (forecast, 60 copies) | 52 of 60 (.867) | at least .97 | **missed** |
| Positive control, 20 planted copies | not run | at least 18 of 20 | stopped at the forecast |
| Unplanted copies with interval within +/-.035 (forecast, 60 copies) | 1 of 60 (.017) | at least .80 for refuted | refuted not allowed |
| Informative twins in `e` / `i` (GC2a) | 12 / 9 | at least 5 each | enough |
| b_c of GC2a, its interval, b_g, Currier, e and i apart | not computed | | |

Other forecast values: SE of b_c .01972, mean b_c of planted copies +.0617, mean b_c of unplanted copies
-.0073, unplanted intervals excluding 0 in 5 of 60.

The unplanted share within +/-.035 is .017, so even a passing power would have left a flat result as undecided,
not refuted. The interval is too wide to show a slope within +/-.035.

## What the counts say

GC2a, T1642's sample: 775 paragraphs, 685 of 3 or more lines, 158 pages with 2 or more of them, 637 scored
paragraphs (median 4 lines and 177 glyphs, up to 29 lines and 1,564 glyphs), 6,361 twin rows over 21 twins
(12 `e`, 9 `i`; `aiin` gives rows to two twins). IT2a: 620 scored paragraphs, 5,838 twin rows. Per-twin A and B
rows are in [counts.md](counts.md). Counts of every listed word match T1639's.

## Commands and exit codes

Python 3.10.0, standard library, one process at below-normal priority. `<dl>` is the download folder.

| Command | Exit |
|---|---:|
| `py -3.10 -B -s scripts/t1647.py check` | 0 |
| `py -3.10 -B -s scripts/t1659.py check` | 0 |
| `py -3.10 -B -s scripts/t1698.py check` | 0 |
| `py -3.10 -B -s scripts/t1698.py counts <dl>` | 0 |
| `py -3.10 -B -s scripts/t1698.py forecast <dl>` | 0 |
| `bash scripts/t1698_forecast_repeat.sh <dl> <scratch>` | 0 |

The forecast run took about 10 minutes. `PYTHONHASHSEED` 0 and 3 gave `counts.json`, `counts.md`,
`forecast.json` and `forecast.md` byte for byte the same as the committed files (CRLF read as LF), so the
two-run check holds for the phases that ran. `scripts/t1698.py control` stops with a message and a nonzero
exit when the forecast is no-go, as designed, so `scripts/t1698_repeat.sh` (control and score repeats) was not
run. `score` was never run.

## What the plan got wrong

- Nothing changed a bar. The forecast bar of 97% of 60 copies needed 59, and 52 came out.
- The plan chose a simulated forecast on shuffled copies, as T1659's did. That sets the interval's width from
  the twin rows and pages and nothing else. The issue's wording ("from counts alone") could be read as a
  closed-form forecast from the counts with no fits. Under that reading the answer would come from the same
  rows and agree in direction, since the width is set by the same counts. No such formula was run.
- The 21 twins with `aiin` in two of them is T1653's reading. T1679's 20-twin reading was planned as a
  sensitivity and was not reached.

## Next

A test on this question needs more run-length twin rows than GC2a has, or a larger effect than +.07. T1659's
glyph-pair twins had enough rows for +.07. This pool has about 6,400 rows, with most of its rows in a few
common twins.
