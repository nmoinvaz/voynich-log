# T1430 plan: independent recount of T129 (DFA exponent of word length, ZL3b A and B)

Written before any count. Reviewer's inputs: T129 section of results/t127_129_092.md, T129's task row, F126.
Not opened before counts: scripts/t127_129_092.py and its imports. Data: dl/ivtff/ZL3b-n.txt only.
Solver unused; `git log -1 --format=%h -- solver` is irrelevant to this task (no anneal call).
No git commit is made (no credentials); "committed counts" = results/t1430/counts_first.txt written and
sha256-logged in results/t1430/order.txt before the reviewed script is read.

## Hypothesis
T129's printed Voynich values follow from its stated rule: A 11,232 units, B 23,039 units, DFA alpha
(scales 4-256) A 0.590, B 0.595, shuffled A 0.525; so both Voynich values sit nearer Vietnamese (0.570)
than chant (0.694), and the call "language-like, refuted" follows. Chant, language and Timm rows are
taken as printed and not recomputed.

## Favors / refutes
- Favors: A and B unit counts and alphas reproduce to the last printed digit under one stated
  convention set, the shuffled A value is within tolerance, and the call follows from the printed rows.
- Refutes: a deciding value fails under every reading in the convention grid, or the call does not
  follow (for example a Voynich value nearer chant than Vietnamese).
- Undecided: a check cannot run (data missing, unit definition cannot be fixed from the report).

## Series construction (baseline convention, fixed now)
- Pages: ZL3b `<fNN...>` headers; A = `$L=A`, B = `$L=B`. Pages with other or no `$L` are excluded.
- Text lines: `<fNN.N,...>` rows. One series per language: all words in file order, lines and pages
  concatenated (no breaks).
- Word separators: `.`, `,`, `<->`, `<~>`, line end. Other `<...>` tags removed.
- `[a:b]`: take a. `{...}`: letters inside deleted (loader as it ran at logging, pre-T796); alternative:
  kept. `@NNN;` is one glyph. `'` is removed. `?` counts as one glyph and the word is kept.
- Glyph units: cth ckh cph cfh ch sh are one glyph each (longest-match left to right, 3-letter first).
- Unit = one word; value = its length in glyphs. Words of length 0 after cleaning are dropped.
Convention grid (to report which readings reproduce the printed counts): `[a:b]` first / second;
`{}` deleted / kept; `?` words kept / dropped; `,` separator / joined; `'` removed / one glyph.
Baseline is used for judging unless it fails the counts and another grid cell reproduces both counts
and both alphas exactly; then that cell is the judged reading and listed in the unstated-steps table.

## DFA (baseline convention, fixed now)
x = word lengths; y = cumsum(x - mean). For each scale s, non-overlapping windows of s points from the
start (remainder dropped), least-squares line removed from each, F(s) = sqrt(mean squared residual
over all windows). Scales: powers of two 4, 8, ..., 256. alpha = OLS slope of ln F on ln s.
Alternatives in the grid: 4 and 2 log-spaced integer scales per octave from 4 to 256; windows from both
ends; F as mean over windows of window RMS.
Alpha is rounded to 3 decimals for comparison.

## Shuffled A
Words of the A series permuted uniformly (stdlib random, seed 1430), alpha per draw; value = mean of
N = 400 draws, SE = sd/sqrt(N). Also report one-draw sd.

## Tolerances (fixed now)
| Value | Type | Match rule |
|---|---|---|
| A units, B units | exact count | equal |
| A alpha, B alpha | exact | equal after rounding to 3 decimals |
| shuffled A alpha | draw-based | abs diff <= 4*sqrt(SE_target^2 + SE_own^2) + 0.0005 |
| call | logic | both Voynich alphas nearer Vietnamese .570 than chant .694; nearest language is Vietnamese; Voynich > shuffled A |
SE_target = SE_own*sqrt(N_own/N_target), N_target = draws the reviewed code ran, read from its code
after my counts. If the reviewed code ran one draw, SE_target is the one-draw sd. If the target's draw
count is not stated anywhere, I report the check under both one draw and N_own and say so.
The shuffled value is not at 0, 1 or a floor, so no pooled-p rule applies.

## Deciding rows
A units, B units, A alpha, B alpha, shuffled A alpha, call. Non-deciding: grid cells other than the one
judged; Timm, chant and language rows (out of scope).
supported if all deciding rows match and the call follows; refuted if one fails (with file:line or
a concrete case); undecided if a check cannot run.
If the logged values reproduce only with the pre-T796 loader (`{...}` letters deleted), I judge under it
and report the committed-loader (letters kept) values beside them.

## Exploratory
Any grid cell chosen after seeing counts is exploratory and labeled so in README.md.
