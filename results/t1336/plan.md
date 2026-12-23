# T1336 · Recount of T635 (#939)

Written before any count. Read so far: issue #939, `results/t635/t635.md`, `plan.md`,
`README.md`, T635's `tasks.csv` row and finding F710. No T635 code, logs or boundary report
has been opened. I did not write T635 or T586 and do not remember T635's code.

## Runner

macmini-m5-pro, python3.14 `-I -B`, standard library only, one process at `nice -n 10`.
The issue names surface-laptop-4 and Python 3.10. The coordinator reassigned the task.
Data: `~/Source/voynich-log/dl/ivtff/{ZL3b-n,IT2a-n}.txt`.

## Parse

1. A page starts at `<fX> <! ... >`. Its section is `$L`. Pages without `$L` of A or B are skipped.
2. Keep locus lines whose type letter is `P` (P0, P1, Pb, Pc, Pr, Pt), in file order.
3. A line is paragraph-initial if it holds `<%>`. No state is carried from `<$>`.
4. Drop `<!...>` comments. Turn every other `<...>` tag into a break.
5. Take the first reading of `[a:b]`, drop braces and `'`, lowercase, read `@nnn;` as `?`.
6. Split at `.`, `,` and spaces. A line with no token is dropped from its page.
7. The opening glyph is the first glyph of the first token. `cth ckh cph cfh ch sh` are single
   glyphs. `?` is kept as a glyph of its own.
8. Gallows are `k t p f cth ckh cph cfh`.

## Counts

- Inside pairs: lines i, i+1 of one page where line i+1 is not paragraph-initial.
- Across pairs: the same, where line i+1 is paragraph-initial.
- Expected: for each page of n kept lines, count ordered pairs of distinct lines (i, j) with j
  noninitial (inside) or initial (across) and the wanted glyphs, divide by n, sum over pages.
- O/E uses all pairs, equal openings included. Reverse O/E swaps the two glyphs.
- The ten directed pairs per section are the ones listed in `t635.md`, in that order.
- MI: plug-in, bits, over inside pairs with unequal openings.
- Null: 2,000 draws, `random.Random(586)` restarted per transcription and section. Each draw
  permutes the lines of every page. A line keeps its glyph and its initial flag.
  z = (observed − null mean) / null SD (population SD).
- A synthetic page with repeated glyphs and paragraph starts checks the expectation against
  every order. A copy without the self-exclusion must fail that check.

## Tolerances

Counts match exactly. Analytic expectations and O/E match exactly at the printed decimals.

The MI z and null mean are draw-based. The coordinator's brief and the issue give different
tolerances. Both are computed, with SE_own the delete-one jackknife SE over my 2,000 draws:

| Name | Band | Source |
|---|---|---|
| strict | 3 × SE_own | coordinator brief |
| issue | 4 × sqrt(2) × SE_own + half the last printed digit | issue #939, equal draw counts |

The coordinator ruled on 2026-12-23 that the issue's band decides. The strict band is reported
beside it and does not set the verdict. The ruling arrived after a 50-draw timing run and before
the full count.

## Deciding rows

The F710 numbers decide:

| Row | F710 value |
|---|---|
| IT2a A, B unequal-opening MI z | 8.2, 11.8 |
| IT2a A, B directed pairs with O/E > 1.3 | 10, 10 |
| Gallows O/E inside paragraphs, ZL A, B | .446, 1.070 |
| Gallows O/E inside paragraphs, IT2a A, B | .495, 1.063 (also as .50, 1.06) |
| ZL B across breaks, observed and expected | 31, 101.5 |
| ZL B inside, observed and expected | 52, 48.6 |
| ZL A across breaks, observed and expected | 5, 26.9 |
| Call by T635's rule | partial |

The `t635.md` table cells are compared too and reported in `checks.csv`, but do not decide.

## Decision rule

From the issue: supported if every deciding value matches and the call follows. Refuted if one
fails under the reviewed code's reading, with a concrete case. Undecided if a check cannot run.

Where a step above turns out to differ from the reviewed code, I first commit my counts, then
read the code, take its convention, list the step in `unstated.csv` and judge under it.
