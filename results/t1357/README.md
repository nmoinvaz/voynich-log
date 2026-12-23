# T1357: independent recount of T163 (first-line words within word length)

Verdict: **supported**, under the reviewed code's conventions for the steps T163's report leaves unstated. All 12 deciding checks pass (9 values, 3 calls). Under the plan's own first reading, the observed values and null means miss at 3 decimals for one reason, listed below; the calls hold under both.

## What was run
Python standard library, one process at a time, `nice -n 10`. `scripts/t1357_recount.py` (recount), `scripts/t1357_grid.sh` (convention grid), `scripts/t1357_checks.py` (scoring). Run: `cd <archive> && python3 -I -B scripts/t1357_recount.py <dl> <out> <draws> [opts]`. Own draws: 2000 (target 200). Two reruns (primary, reviewed conventions, checks.csv) were byte-identical.

Order of work: plan.md (tolerances) written first; primary counts written next (`counts_primary_*.txt`, sha256 in `counts.sha256`); only then were `t162_169.py` and `t156_161.py` read, and their conventions added as options to my own script.

Control first: Latin passes (p .836 against the .05 bar), so the Voynich rows were scored.

## Results under the reviewed conventions (decide the verdict)
| Row | Target | Own | Tolerance | Result |
|---|---:|---:|---:|---|
| Latin JS | .207 | .2068 | exact 3 dp | pass |
| Latin null mean | .209 | .2088 | .0011 | pass |
| Latin p | .826 | .836 | .113 | pass |
| A JS | .416 | .4160 | exact 3 dp | pass |
| A null mean | .325 | .3260 | .0022 | pass |
| A p | .005 | .0005 (floor, 2000 draws) | floor | pass |
| B JS | .309 | .3094 | exact 3 dp | pass |
| B null mean | .229 | .2300 | .0014 | pass |
| B p | .005 | .0005 (floor) | floor | pass |
| A p < .01, B p < .01, Latin p >= .05 | yes | yes | - | pass |

Counts (target prints none): A 234 paragraphs, 1,557 lines, 11,231 tokens, 1,664 first-line tokens; B 477, 2,466, 23,027, 4,280; Latin 1,499 paragraphs of 5 lines of 8 words.

Under the plan's own reading (reference, `counts_primary_2000.txt`): Latin .204 / .206, A .427 / .344, B .318 / .246 (JS / null mean). Six of 12 pass; the calls pass. The six misses are the three observed values and three null means, all traced to the step below.

## Unstated steps
Effect = change in the 3-decimal values when only that step is flipped (grid_summary.txt, exploratory).

| Step | Plan reading | Reviewed code | Effect | Source |
|---|---|---|---|---|
| Later lines (2 on) first word | all words kept | first word dropped on every line | **decisive**: A .427 to .418, B .318 to .310, Latin .204 to .207 | t162_169.py:67 |
| Word filter | drop only `?` words; `@NNN;` one glyph | keep only words fully `[a-z]+` after markup; `<~>` removed (words join) | A .418 vs .416, B .311 vs .309 after the step above | t130_133.py:17-20 |
| Paragraph bounds | `<%>` to `<$>` | start at `<%>`, locus `@`, or a new page; `<$>` unused | none at 3 dp | t130_133.py:18; t156_161.py:12-19 |
| Length unit | glyph units, no cap | glyph units, capped at 10 | none | t162_169.py:67; slot_types/song_check TOK |
| Bin weights | bins in both groups, renormalized | denominator all tokens in all bins, no renormalizing | none | t162_169.py:68-69 |
| Latin tokens | whitespace, lowercase | letter runs (L, M classes), NFC, per verse; 1,499 paragraphs | none beyond the Latin first-word step | slot_types.py:31-45; t156_161.py:21-25 |
| Latin length | characters | characters | - | - |
| JS | base 2, no smoothing | base 2, no smoothing | - | t156_161.py:100-104 |
| Null | one random line per paragraph, all lines eligible | same | - | t162_169.py:70 |
| p | (1 + #ge) / (draws + 1) | same, 200 draws, Random(4) | - | t162_169.py:70 |
| Language | `$L` of page | `$L` of page | - | t130_133.py:13 |
| Commas | split | split | - | t130_133.py:19 |
| `[a:b]`, `{..}`, `<->` | first alternative, braces dropped, split | same | - | t130_133.py:17-19 |

The first row is a plan defect: T159's and T163's rows say "first lines (first word excluded) vs lines 2+", which reads as only the first line losing its first word. The code drops every line's first word. The report and rows should say so.

## Defects in my own run
- First primary run measured Latin length in glyph units (merging `ch`, `sh`); plan.md says characters. Fixed and rerun before scoring; the first output is kept as `defect_latin_glyphunit_*.txt`. Latin JS changed by less than .0005.
- `anomalies` in `grid/reviewed_all.txt` counts pages ending mid-paragraph under my own bounds rule; it is not used in the `para=start` mode and is not a data finding.

## Dependence on draws
The three observed JS values are exact and draw-free. Null means and p depend on random draws; null mean SE is .00004-.00013 at 2000 draws, so those rows are not near the tolerance edge (largest gap .001 against tolerance .0022). The A and B calls rest on 0 of 2000 null draws reaching the observed value.

## Files
`plan.md`, `checks.csv`, `counts_primary_200.txt`, `counts_primary_2000.txt`, `counts.sha256`, `grid/` (13 runs), `grid_summary.txt`, `defect_latin_glyphunit_*.txt`; scripts above.
