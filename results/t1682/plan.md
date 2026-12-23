# T1682 · Independent recount of T1667 (#1285): plan

Written before any count. Python standard library, one process per run, `nice -n 10`.
No solver is used. Review only: nothing here decodes the manuscript.

## Question

Do the logged T1667 values follow from its stated rule when recomputed by a runner who
did not write T1667, T1665 or T404? It is a question about a copyist's eye returning to the
exemplar at the line turn.

## Inputs read before counting

`results/t1667/{README,plan}.md`, `results/t1665/{README,plan}.md`, `results/t404/t404.md`,
and the T404, T1665 and T1667 rows of `tasks.csv`. No t404, t1665 or t1667 script is opened,
imported or run before `blind.csv` is written. The loader, the pairs, both nulls, the
bootstrap, the Latin pour and the controls are rebuilt from those texts in
`scripts/t1682_recount.py`.

## What would favor and refute

- Supported: every deciding value below matches within its tolerance, the gate outcomes
  (pass or fail) agree, and the call (refuted: both upper bounds below 1.5, neither lower
  bound above 1) follows.
- Refuted: any deciding value misses its tolerance, or a gate flips, or the call changes.
  The failing case is named with file:line.
- Undecided: a check cannot run (a file does not load, two runs differ).

## Rebuilt rule (from the reports; steps the reports leave open are listed in README)

- Loader: paragraph (`P`) lines of pages with `$L=A` or `B`. First reading of `[a:b]`.
  Braces dropped, contents kept. `,`, `<->` and `<~>` split words. Other `<...>` tags removed.
  A token not plain `[a-z]+` keeps its place as unreadable. A line with no readable word
  stays in the list.
- Turn pair: last word of line i, first word of line i+1; adjacent in the list, same page,
  i not paragraph-end (`=`), i+1 not paragraph-start (`@` or `*`), both readable.
- Inner pair: positions j, j+1 of one line, neither the line's first nor last position,
  both readable.
- Turn null: next-line first word re-drawn from the readable first words of the other
  non-paragraph-first lines of the page (itself if alone). Inner null: second word re-drawn
  from the readable inner positions of the page, leaving out its own position and the
  first word's position (the pair itself if nothing else). Literal inner null: leaves out
  only its own position. E is the exact sum of per-pair probabilities.
- R = (O_turn/E_turn)/(O_inner/E_inner), sums over pages. Interval: 1,000 resamples of the
  pages that hold any pair, 26th and 975th sorted values, O_inner = 0 counted as infinity.
- Controls: Latin Bible poured into each transcription's lines (unreadable slots stay
  unreadable). Planted arm: round(0.01 T) turns get the next first word replaced by the last
  word; 20 copies starting at k*(len//20) with wrap; bar lower bound above 1 in at least 18.
  Plain arm: amended bar, lower bound above 1 in at most 2 of 20 (the issue's first bar,
  interval includes 1 in at least 18, is also reported). Forecast: 200 planted copies from
  c*(len//200); bar at least 194 of 200.

## Tolerances (fixed now)

Exact quantities must match to their last printed digit: paragraph lines, pages with a pair,
turn pairs, inner pairs, O_turn, O_inner, the 1% plant sizes, the list of turn repeats with
loci.

Draw-based quantities match if

    |mine - target| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit.

- E_turn, E_inner. T1667's README says the printed E is the mean of 1,000 draws from the
  exact page distribution. Mine is exact (SE_own = 0). SE_target = sqrt(sum p(1-p) / 1000).
  I also print whether the exact E rounds to the printed value. If the target's code turns
  out to print the exact expectation, the exact-digit rule replaces this one (stated in
  README).
- O/E, R, and the inner-rate expectation E_turn * O_inner/E_inner: by the delta method from
  the relative SE of the E values it uses, plus half a last digit.
- R interval bounds: SE_own is the standard deviation of the bound over 20 bootstrap
  seeds of 1,000 resamples; SE_target is taken equal (same procedure, 1,000 resamples), and
  the relative E noise above is added in quadrature.
- Control counts k of n copies (planted, plain, forecast): shares compared with
  SE = sqrt(p(1-p)/n) from the pooled value pbar = (k_target + k_own + 1)/(2n + 2) for each
  run, so both SE are equal; tolerance 4 * sqrt(2) * SE + 0.5/n. Counts compared this way
  are draw-based because my seeds and my Latin cleaning are not T1667's.
- Gate outcomes (pass or fail against the bar) must agree exactly. A gate decided by one
  draw is judged by the share rule above, not as exact.
- Where a value depends on set or dict order: reported over `PYTHONHASHSEED` 0 to 4.

## Rows that decide the verdict

| Row | Source value |
|---|---|
| Paragraph lines | 4024 / 4023 |
| Pages with a pair | 196 / 196 |
| Turn pairs | 3234 / 3262 |
| Inner pairs | 22220 / 21889 |
| O_turn, O_inner | 6, 246 / 8, 250 |
| E_turn, E_inner | 10.1, 201.7 / 9.4, 197.3 |
| Turn O/E, inner O/E | 0.59, 1.22 / 0.86, 1.27 |
| R | 0.49 / 0.68 |
| R lower, upper bound | 0.09, 1.11 / 0.24, 1.30 |
| Expected turn repeats at the inner rate | 12.3 / 11.8 |
| Planted arm, plain arm, forecast counts and gates | 20/20, 1/20, 200/200 and 20/20, 1/20, 200/200 |
| The call | refuted in both |

Not deciding (reported, compared where the report prints a value): R by Currier A and B,
the literal inner null, turn repeats by locus (but see the exact rows above), the
shuffled-manuscript and plain-Latin shares with an upper bound below 1.5 in the plan's
forecast table (73/200, 70/200, 30/200, 41/200), the 0-over-0 convention.

## Commands

    sh scripts/t1682_run.sh OUT HASHSEED      # controls, counts, forecast; 4 processes at most, nice -n 10
    python3 -I -B scripts/t1682_blind.py OUT CSV
    python3 -I -B scripts/t1682_checks.py BLIND.csv FINAL.csv checks.csv

Stages of `scripts/t1682_recount.py DL DL/bible OUT STAGE [NAME]`: `counts` (pairs, nulls,
bootstrap, nothing from Latin), `controls` (Latin arms), `forecast`. Each full run is done twice
under different `PYTHONHASHSEED` and the outputs compared with `cmp`.

## Order of work (recorded as it happened)

1. This file, with tolerances, written before any count.
2. Controls and counts run with a loader built from the reports (`scripts/t1682_recount_blind.py`,
   outputs in `blind_run1`, `blind_run2`). `blind.csv` written from them.
3. Only then were `scripts/t404_split_words.py` and its imports (`t328_gap_junction.lines`,
   `t356_vertical_word.pour`, `t231_naibbe_hybrid.clean`, `t227_228.bible_u`) read. No t1665 or
   t1667 script was supplied, so none was read.
4. Conventions taken from that code (README lists them); tolerances unchanged. Final runs in
   `run1`, `run2`; `checks_all.csv` is the final comparison and `checks.csv` merges both stages.
