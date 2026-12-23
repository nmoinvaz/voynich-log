# T1627: recount of T069 (Naibbe short-range reuse sweep, F064)

**Verdict: supported.** All 31 deciding values in checks.csv match under the reviewed code's
conventions, every gate holds at every rate, and the call follows: raising the reuse rate from 0.004
to 0.10 does not give the Voynich's local reuse or edge coupling.

The blind count failed 13 of its rows (blind.csv). Each failure sits on a step the reports leave
open (unstated.csv). The gates held in the blind count too.

## Values against tolerances

Code convention with its seeds 0 to 4. "Own seeds" repeats the draw-based values with seeds 1000
to 1004.

| Value | Logged | Code convention | Own seeds | Tolerance |
|---|---:|---:|---:|---:|
| groups, each rate | 33,288 | 33,288 | | exact |
| edge MI excess 0.004 | +0.007 | +0.0075 | +0.0075 | 0.0014 |
| edge MI excess 0.02 | +0.009 | +0.0087 | +0.0085 | 0.0014 |
| edge MI excess 0.05 | +0.009 | +0.0095 | +0.0091 | 0.0012 |
| edge MI excess 0.10 | +0.006 | +0.0059 | +0.0061 | 0.0015 |
| stream rho 0.004 | -0.09 | -0.091 | | exact |
| stream rho 0.02 | -0.20 | -0.202 | | exact |
| stream rho 0.05 | -0.06 | -0.055 | | exact |
| stream rho 0.10 | -0.08 | -0.080 | | exact |
| reuse excess % 0.004 | -0.5 | -0.49 | -0.41 | 0.28 |
| reuse excess % 0.02 | -0.4 | -0.36 | -0.37 | 0.47 |
| reuse excess % 0.05 | -0.5 | -0.46 | -0.47 | 0.38 |
| reuse excess % 0.10 | -0.8 | -0.77 | -0.58 | 0.40 |
| lag 1, lowest and highest rate value | 0.43, 0.51 | 0.431, 0.509 | | exact |
| lag 2 at 0.004 and 0.10 | 0.75, 1.07 | 0.747, 1.074 | | exact |

Voynich reference, braces deleted as the loader did when the task was logged:

| Value | Logged | Code convention | Committed loader |
|---|---:|---:|---:|
| A edge MI excess | +0.118 | +0.118 | +0.119 |
| B edge MI excess | +0.226 | +0.226 | +0.225 |
| A stream rho | +0.46 | +0.459 | +0.453 |
| B stream rho | +0.62 | +0.622 | +0.616 |
| A reuse %, 300-word pseudo-pages (T068) | +4.0 | +3.96 | +3.50 |
| B reuse %, 300-word pseudo-pages | +2.8 | +2.84 | +2.74 |
| A reuse %, manuscript pages (F064) | +2.4 | +2.44 | +2.49 |
| B reuse %, manuscript pages (F064) | +2.8 | +2.82 | +2.85 |
| A lag 1 | 1.25 | 1.247 | not applicable |
| B lag 1 | 1.24 | 1.242 | not applicable |

Under the committed vx.py loader (scripts/vx.py, braces kept since T796) A's rho prints +0.45, not
+0.46. The rerun of scripts/t068_naibbe.py with that loader prints A +0.119, +0.45, +3.5% and B
+0.225, +0.62, +2.7%. No T069 value and no gate depends on the loader. The lag loader
(scripts/repeat_screen.py:77) still deletes braces.

## Rerun of the committed script

scripts/t069_naibbe_sr.py, unchanged, prints a table byte-identical to results/t069.md
(rerun_t069.md, runs.log).

## Unstated steps

unstated.csv lists 12 steps and the printed values each one moves. The ones that matter most:

- traits() cuts both the Naibbe text and the Voynich into 300-word pseudo-pages and pairs words
  across line breaks.
- No committed script prints T069's lag 1 and lag 2 values. They reproduce with
  repeat_screen.ratios over all 33,288 words in 300-word pages. The eight-measure routine used for
  the T068 table stops at 20,000 words (scripts/numeral_tables.py:98) and would give lag 1 0.47 to
  0.58.
- Glyph units, rho cell selection, tie order and line cutting each change some printed rho.

None of the alternatives lifts edge coupling to +0.089 or reuse to +2.0% on any Naibbe text in the
printed changes listed, and none turns a rho positive.

## Blind failures

| Rows | Cause |
|---|---|
| rho 0.004, 0.02, 0.05 | 8-word lines and unseen cells, where the code uses file lines and seen cells |
| lag 1 lowest and highest, lag 2 at 0.004 and 0.10 | pairs inside 8-word lines, where the code pairs inside 300-word pages |
| Voynich A, B edge MI; A reuse; A, B lag 1 | manuscript pages and pairs inside lines |
| Voynich A rho | unseen cells and sorted tie order |

## Independence

Read before blind.csv was pushed: results/t069.md, results/t068.md, the T069 and T068 rows, F063,
F064, issue #1230 and the docstrings of the three reviewed scripts. Also read, because the T068 row
defines its traits by reference: the T045, T054 and T066 rows and F048, F049 and F062. Their notes
name 8-word lines, a brace-deleting loader, EVA-letter edits, same-page lookback and tie ranking by
order. The sr files were looked at. No reviewed code was run or imported before the push.

The issue names another machine and Python 3.10. This run used a Mac and Python 3.14.

## Commands

Exit codes are in runs.log. All are 0.

    sh scripts/t1627_run.sh > results/t1627/runs.log

The run script calls t1627_blind.py, t1627_check.py and t1627_variants.py twice each and compares
the outputs, then t1627_base.py (the variant script's base settings equal checks.csv), then the T069
rerun. No set order enters any value. blind.csv was also identical under PYTHONHASHSEED 0 to 4
before it was committed. t1627_blind.py runs on import, so t1627_check.py rewrites blind.csv with
the same bytes.

## Text slips

- findings.csv:65 (F064): "it only lifts exact repeats at lag 2 (0.75 to 1.07)". The values by rate
  are 0.75, 0.84, 0.79, 1.07, so the rise is not steady.
- findings.csv:65 (F064): lag 1 and lag 2 cite results/t069.md, which has no lag column.
- findings.csv:65 (F064): "Voynich: reuse +2.4/+2.8%" is on manuscript pages. The Naibbe values it
  is set against use 300-word pseudo-pages, on which Voynich A gives +4.0%.
