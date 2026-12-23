# T1498: independent recount of T119 (issue #1101)

**Verdict: supported.** All 25 table values of T119 reproduce at every printed digit under the
reviewed code's conventions, and the call follows: undecided, with only Latin and Finnish passing
both bars. "Kept across lines" moves a lot with the draw seed, so its single-seed figures are not
stable estimates.

| Acceptance criterion | Verdict | Number |
|---|---|---|
| Verse counts (exact) | match | 4,000 ×4, Vietnamese 3,358 |
| Last info (no draws) | match | 1.14, 0.58, 0.98, 1.02, 0.80% |
| Kept across lines | match | 44.7, 31.8, 121.9, 43.1, 40.9% |
| 8-word cuts kept | match | 72.2, 113.5, 135.3, 99.1, 112.0% |
| First info (not deciding) | match | 0.34, 0.55, 1.24, 1.43, 1.00% |
| Call | match | undecided; Latin and Finnish pass both |

Order of numbers: Latin, Italian, German, Finnish, Vietnamese. `checks.csv` holds all 32 rows with
file:line. No row fails.

## What ran

| Command | Exit |
|---|---:|
| `py -3.10 -I -B scripts/t1498_blind.py BIBLES results/t1498/blind.csv` | 0 |
| `py -3.10 -I -B scripts/t1498_recount.py BIBLES results/t1498` (twice, byte-identical) | 0 |
| `py -3.10 -I -B scripts/t1498_compare.py . results/t1498` | 0 |

`BIBLES` is `../../voynich-log/dl/bible` (COMMIT.txt 44e5fca1). One process, below-normal priority,
about 15 minutes a run, nearly all of it the 1,000-seed spread.

## How independent

- plan.md was pushed before any count (571aacec), then the blind counts (dea5cd63).
- Before the blind push I read the T119 table, the T106 and T119 task rows, F102, F116, the issue,
  the `##` headings of t117_122.md and the top docstring of t117_122.py. The report and docstring
  do not say how verses are cut or which files are used.
- The blind pass matched the verse counts, including Vietnamese 3,358. It did not match the
  information or kept values: it used other definitions (see the table below).
- After the push I read t117_122.py, t106_verse.py, mx.py and `edge_info` with its entropy function
  in t101_104.py. The judged script is written fresh and imports none of them.
- The judged "kept" replays the reviewed seeds (sample seed 1, shuffle seeds 0 to 4). That tests the
  computation, not the seed choice. The 1,000-seed spread tests the choice.
- I have read coords.py and fold.py in earlier tasks. T119 imports neither.

## Unstated steps

Neither the report nor the task rows state these. Each was taken from the reviewed code. "Effect"
is what changes under the alternative (`unstated.csv`, Latin, Italian, German, Finnish,
Vietnamese).

| Step | Convention taken | Alternative and effect |
|---|---|---|
| Files | `<Language>.xml`; Vietnamese.xml, not -tok | -tok: 3,356 verses, kept 44%, cuts 87% |
| Verse | one `<seg>`; unescape, lowercase, then NFC | no unescape: German kept 92%. No lowercase: kept and first info move. No NFC: none |
| Words and units | runs of `[^\W\d_]`, one letter per unit | keeping combining marks: none |
| Which verses | 3 to 15 words, first 4,000 in file order | random 4,000: kept 12, 14, 45, 21, 41% |
| Pages | 30 verses; across pairs stay inside a page | one page: kept 44, 32, 136, 42, 36% |
| First and last info | share of symbol entropy explained by first, middle or last place; lines of 3+ words; no shuffle | over place entropy: last 4.4, 2.1, 4.1, 3.3, 4.4% |
| Short lines in info | left out | included: none (every verse has 3+ words) |
| Coupling | MI of (last letter, next first letter) minus its mean over 5 shuffles of the second letters | 100 shuffles: kept 42, 32, 132, 41, 39% |
| Kept | across excess over within excess on an equal-size sample | all within pairs: kept 44, 34, 85, 39, 36% |
| Seeds | sample 1, shuffles 0 to 4 | see the spread below |
| 8-word cuts | the chosen verses' words, cut every 8, pages of 30 lines | |

No value depends on set or dict order.

## Tolerances

The plan's bar for a draw-based value is 4 standard errors of the difference plus half a digit.
With one draw set per run the seed spread is so wide that the bar runs from 30 to 147 points. It
could hardly fail. The stronger evidence is that all 10 draw-based values also match at the printed
digit. The 1,000-seed means also lie within their own bar (`seed_mean_verdict`).

## Seed spread of "kept" (not deciding)

| Language | Logged | Mean | SD | 95% range | Seeds with kept <= 50% |
|---|---:|---:|---:|---|---:|
| Latin | 45 | 41 | 12 | 23 to 71 | 803 of 1,000 |
| Italian | 32 | 37 | 5 | 28 to 49 | 980 |
| German | 122 | 95 | 15 | 71 to 130 | 0 |
| Finnish | 43 | 44 | 14 | 25 to 79 | 741 |
| Vietnamese | 41 | 42 | 7 | 31 to 56 | 880 |

- The call holds under every seed. Italian and Vietnamese fail the last-info bar with no draws, so
  "supported" is out. Their kept never reaches 80%, so "refuted" is out.
- "Only Latin and Finnish pass both" holds less firmly. Latin passes the kept bar in 80% of seed
  sets and Finnish in 74%.
- German 122% is near the top of its range.
- The 8-word cuts spread more (SD up to 26, Finnish mean 124 against 99 logged).
- German last info is 0.985%: it prints as 1.0% but sits under the bar. German fails on kept anyway.

## Files

- `plan.md`, `blind.csv`: frozen plan and blind pass (`scripts/t1498_blind.py`).
- `recount.json`: judged values, seed spread and toggles (`scripts/t1498_recount.py`).
- `checks.csv`, `spread.csv`, `unstated.csv`: from `scripts/t1498_compare.py`. Its negative control
  compares each language with the next one's row and fails 12 of 25.
