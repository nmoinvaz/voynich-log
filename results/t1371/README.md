# T1371: recount of T109 and T115

## Verdict

**supported.** All 73 deciding rows pass under the reviewed code's conventions with the loader as logged (letters inside `{...}` deleted): 69 numbers, two Dante controls and two calls. T109 stays undecided (largest A or B ratio 1.147, B lag 3, p .015). T115 stays refuted (A 1.02, B 1.00).

Under the present loader (braced letters kept) 66 of the 69 numbers pass. The 3 failures are real shares, which must match exactly:

| Value | Source | Logged | Present loader |
|---|---|---:|---:|
| T109 B lag 1 share | results/t109_112.md:11 | 10.3% | 10.5% |
| T109 B lag 3 share | results/t109_112.md:13 | 11.6% | 11.7% |
| T115 A lag 1 share | results/t113_116.md:27 | 23.0% | 23.1% |

Both calls also follow under the present loader. The 6 present-loader values in the correction notes (findings.csv:107 and 113) match.

No tolerance was changed after the counts. No tolerance failure arose under the judged reading.

## Blind first pass

The blind pass (commit "Add T1371 blind first pass", values.csv) missed 18 of the 52 report cells with braces deleted and 20 with braces kept. Every miss traces to the steps below. The blind A and B ratios lead to the same two calls.

## Unstated steps

Each was taken from the reviewed code. The effect column is the number of deciding values that fail when that step alone is reverted to the blind choice (unstated.csv).

| Step | Where | Blind choice | Failing values |
|---|---|---|---:|
| Dante page is 30 consecutive verses, not a canto | scripts/t106_verse.py:13 | canto | 18 |
| Only all a-z words count; others are dropped before taking the last word | scripts/vx.py:38 | every token | 7 |
| Glyph is cth, ckh, cph, cfh, ch, sh or one letter | scripts/song_check.py:22 | one character | 6 |
| Braced letters deleted | issue #974 | kept | 3 |
| Dante verse selection | scripts/t106_verse.py:22-23 | lines under canto headings | 1 |
| Pages under 4 lines dropped | scripts/t109_112.py:32 | every page | 0 |

The T115 Dante check has no stated threshold. It is counted as passed when the lag 2 ratio is above 1; it is 2.43.

## Slips

No mismatch was found between the report tables, F106, F112 and the recount. Two points in the code are not visible from the reports.

- scripts/vx.py:38: "last word" is the last all a-z word, not the line's last word. An earlier word stands in on 16 A and 27 B lines (explore.csv).
- scripts/t106_verse.py:22-23: the Dante cut loses the first verse, because slicing at "Nel mezzo" removes its indent. It also counts two cantica titles and the trailing character table as verses. It has 14,260 "verses" against 14,233 in a clean cut. The clean cut's real shares are 66.6% at lag 2 (final 2) and 75.2% at lag 2 (final 1), so the control is unaffected (exploratory, explore.csv).

## Run

From the repository root, on macOS, Python 3.14, standard library only. The issue names another machine and Python 3.10. Each command exited 0. A second run gave byte-identical CSV files (`cmp`).

    nice -n 10 python3.14 -I -B scripts/t1371_recount.py
    nice -n 10 python3.14 -I -B scripts/t1371_checks.py
    nice -n 10 python3.14 -I -B scripts/t1371_explore.py

Inputs: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt and ~/Source/voynich-log/dl/verse/dante.txt. Shuffles use this recount's own seed (1371), not the reviewed code's.

Files: plan.md, values.csv (blind), recount.csv (reviewed conventions, both loaders), checks.csv, unstated.csv, explore.csv.
