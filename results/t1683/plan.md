# T1683 plan: does an independent recount reproduce T1655's recto against verso drift?

Review only. Python 3.13 standard library, `nice -n 10`, at most 4 processes. Written before any count.
No t1600, t1607, t1634 or t1655 script has been opened, imported or run. Read before counting:
`results/t1655`, `results/t1634` README and plan, `results/t1607/plan.md`, `results/t1600/plan.md`,
`results/t442/t442b_tables.json` and its plan, and the T1607, T1634 and T1655 rows of `tasks.csv`.
No solver is called (`git log -1 --format=%h -- solver`: 7c171fc2). Nothing about the manuscript's meaning is read.

Inputs (SHA-256 match the reviewed plans, checked with `sha256sum`):
`dl/ivtff/GC2a-n.txt` b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f,
`results/t442/t442b_tables.json` 688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f.

## Values under review (T1655 README)

| Value | Target |
|---|---|
| pages kept, rectos / versos | 88 / 85 (T1634) |
| paragraph lines, rectos / versos | 1,789 / 1,615 (T1634) |
| twin pairs ch/sh, o/qo, t/k | 15, 22, 24 |
| D rectos, D versos, difference, by pair | table in T1655 README, GC2a "all" rows |
| pooled difference | -.0090, interval -.0286 to +.0079 |
| o/qo difference | -.0380, interval -.0695 to -.0066 |
| planted arm | 20 of 20 intervals exclude 0 |
| equal arm | 20 of 20 intervals include 0 |
| forecast | .985 planted, .993 equal |
| call | refuted (interval includes 0, inside -.03 to +.03) |

## Which rows decide

Deciding: pages and lines; twin pair counts; the pooled and o/qo differences and their interval ends;
the two arm counts; the gate outcomes; the call. Checked but not deciding: the other per-pair D, the
control arms' mean difference and half width, the forecast numbers, Currier A and B rows. IT2a is not
rebuilt (the hypothesis is about GC2a), so its rows are untested, not failed.

## Tolerances (fixed now)

| Kind | Rule |
|---|---|
| counts, D, differences (deterministic) | equal to the last printed digit |
| bootstrap interval end (1,000 draws) | 4 x sqrt(2) x SE_q + .00005, SE_q = sqrt(.025 x .975 / 1000) / (.0584 / s), s = (hi - lo) / 3.92 from the target's printed interval |
| arm count (20 copies) | pooled SE: pbar = (20 + own + 1) / 42, SE = 20 sqrt(pbar (1 - pbar) / 20) counts, pass if abs(20 - own) <= 4 sqrt(2) SE + .5 |
| gate (18 of 20) | judged by the arm-count rule above, not as exact; my own gate result is also reported |
| mean arm difference | SD of copies (planted .0108, equal .0071, from T1655 / T1634) / sqrt(20), difference of two, x4, + .00005 |
| forecast | recomputed from the stated normal formula; equal SD .0071 compared with my copies' SD, not judged |

Interval end tolerances (from the target's widths): pooled +-.0045 (s = .00931, SE_q = .00079); o/qo
+-.0077 (s = .01605, SE_q = .00136). Forecast: planted P(Z > (.04 - .019) / (.019 / 1.96)) = .985;
equal P(abs(Z) < .019 / .0071) = .993.

Bootstrap draws cannot match the target's exactly (the draw scheme is not stated), so a match is
within the tolerance, not identical.

## Rebuild (my reading of the plans)

Conventions I take now. Each is an unstated step; the reviewed code is read only after `blind.csv`.

| Step | Convention taken |
|---|---|
| lines | locus `@` or `+` with type starting `P`; page names from `<fNN>` headers |
| tags | every `<...>` removed (`<%>`, `<$>`, `<@H=2>`) |
| words | split at `.` and `,`; empty pieces skipped; GC2a has no `{}`, `[]`, `'`, `<->`, `<~>` |
| units | `@nnn;` or one character |
| word drop | any unit `?`, `!`, `@nnn;`, or one the table maps to `?`, or not in the table |
| render | table concatenation |
| line | at least 4 kept words |
| glyphs | greedy `cth ckh cph cfh ch sh`, else one character |
| rightwardness | index / (n - 1) over kept words; mid-line is neither first nor last |
| pages | drop names ending in a digit, `fRos`, `f101r`, `f101v`, pages with no kept line; side is the final `r`/`v` |
| twin type counts | mid-line tokens over kept pages of both sides, at least 30 for each form |
| ch/sh | A first glyph `ch`; B the same with first glyph `sh` |
| o/qo | A first glyph `o`; B is `q` + A |
| t/k | A holds glyph `t` or `cth`; B replaces one such glyph by `k` / `ckh`; each distinct (A, B) is a pair |
| D, side | sum over twin pairs with both forms present on that side of w (meanA - meanB) / sum of w, w = nA + nB on that side or sample |
| statistic | sum over glyph pairs of W (Dv - Dr) / sum W, W = nA + nB over both sides (fixed) |
| bootstrap | `random.Random(1634)`; per draw rectos then versos, `randrange` per page; 25th and 975th smallest of 1,000 |
| shuffled copy | mid-line words of each line of the side shuffled, first and last held |
| plant | right to left over mid places, a word of the family moves with probability p, swapping with a place drawn uniformly among places to its right holding a non-family word |
| family | `ch` words: first glyph `ch`; `o` words: first glyph `o`; `t` words: holding `t` or `cth` |
| calibration | bisection on p, 200 copies of the side's lines, draws fixed per place across steps, my own seeds; D of that side with the fixed twin list |
| copy seeds | `1634:{arm}:{pair}:{side}:{k}` strings to `random.Random` |
| per copy | one shuffled copy per glyph pair and side, bootstrap draws identical for every copy |
| arms | planted +.015 rectos / +.055 versos; equal +.035 both; 20 copies each |

If a deciding value fails, I try the reviewed code's convention only after reading it and label that
exploratory.

## Plan for runs

1. `scripts/t1683_real.py` counts, per side and pair, D and the interval; writes `real.json`.
2. `scripts/t1683_ctl.py` runs the two arms (processes split by arm); writes `control.json`.
3. `blind.csv` is written from both, then the reviewed scripts are read.
4. Two runs byte-identical; the real run again under `PYTHONHASHSEED` 0 to 4.
