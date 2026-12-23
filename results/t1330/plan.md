# T1330 plan: independent recount of T702 (written before any count)

Reviewer: a runner who did not write T702 or T658. Python 3 standard library only.
Inputs read before the recount: results/t702/t702.md (the report), the T702 task row, F783,
STRUCTURE.md, and the T658 and T643 task rows for the name of the vertical null. No T702 script,
log, plan or notes file was opened. Counts below were not seen before this file was written.
Scripts: scripts/t1330_count.py (counts, tables, rho), scripts/t1330_draws.py (draws), scripts/t1330_check.py (checks).

## Hypothesis

T702's manuscript values (F783) follow from its stated rule when recomputed independently.

Favors it: every deciding value below matches under the stated tolerance.
Refutes it: one deciding value fails under the reading chosen here and under the reviewed code's
convention once read, with a concrete case (file:line in checks.csv).
Undecided: a check cannot run.
Strongest alternative: the numbers depend on a parse or null choice the report leaves open, so a
different defensible reading gives different values. That is a plan defect, listed in the
unstated-steps table, not a failing check.

## Rule as I read it (fixed before running)

Corpora: ZL3b-n and IT2a-n, running-text lines only (locus type starts with P).
Paragraph = lines from one `<%>` to the next `<$>`, within a page.
Classes (12): q, ch, sh, o, d, y, s, t, k, p, f, other. Bench gallows cth ckh cph cfh count as t k p f.
Word = text between `.` and `,` after removing `<...>`; `[a:b]` takes a; `{xy}` keeps xy; `@nnn;` is one
unreadable glyph (class other); `?` is class other.

- Vertical: first-glyph class of line i above line i+1, adjacent lines in a paragraph, a != b.
  Expectation exact: first, second and last lines of a paragraph stay, the middle lines are permuted
  uniformly (the shuffle named in T702's control b). A paragraph of 3 or fewer lines is fixed.
- Horizontal: first-glyph class of word i to word i+1 inside a line, words 2 onward (the opener is
  not used), a != b. Expectation exact for uniform shuffles of words 2..n within each line.
  Raw p: one-sided upper tail, (1 + draws with count >= observed) / (draws + 1), from shuffles.
- Junction: last-glyph class of word i to first-glyph class of word i+1, same word set as horizontal.
- Eligible: expected >= 5 in ZL3b for that table (ordered pairs a != b). Both-eligible set fixed from ZL3b
  and reused for IT2a.
- Table statistic: Spearman rho (average ranks) of natural-log O/E between vertical and horizontal
  (and vertical and junction) over pairs eligible in both.
- Interval: 2,000-draw page bootstrap, pages resampled with replacement, observed and expected summed
  over the resampled pages, same pair set, 2.5 and 97.5 percentiles. Repeated 10 times to get the
  draw error.
- Seven pairs: y>o, y>d, o>q, d>q, s>q, q>ch, q>sh.
- Verdict rule from the task row: line-like if the interval lies above .3 and >= 5 of 7 horizontal
  O/E > 1 with p < .05; unlike if the interval includes 0 and <= 2 of 7; else mixed.
- Controls (a) and (b) of T702 are synthetic and out of scope of this recount (not rerun).

## Tolerances (written before any count)

| Value | Kind | Match rule |
|---|---|---|
| Eligible-pair counts, pages, every V/H/J observed count | exact count | equal |
| V/H/J expected (shuffle means) | exact analytic | within 0.05 of the printed value (half the last digit, 0.1 print) |
| O/E (2 decimals), log O/E (2 decimals) | derived from exact | within 0.005 of the printed value |
| rho (point), junction rho | exact | within 0.0005 of the printed value |
| Raw p of the seven pairs | draws, own N = 20,000 | within 4*sqrt(SE_t^2 + SE_o^2) + 0.00005; SE_o = sqrt(p(1-p)/N_o); target draws not reported: taken as 10,000 (printed minimum p .0001 = 1/10,000), so SE_t = SE_o*sqrt(N_o/10,000) |
| Interval bounds (lower, upper) | draws, own 10 x 2,000 | within 4*sqrt(SE_t^2 + SE_o^2) + 0.0005; SE_o = sd over the 10 repeats / sqrt(10); target 2,000 draws, so SE_t = SE_o*sqrt(20,000/2,000) |
| Verdict calls (mixed, unlike) and counts "1 of 7" | derived | equal |

Own draws are fixed seeds (Random(1330)); the draw results are deterministic.

## Deciding rows

Exact: observed V/H/J counts of the seven pairs; eligible counts; expected and O/E of the seven pairs
in V and H; sh>q H 1.95 and V 31 against 31.6; rho (ZL .200, IT2a .201, junction -.023, -.110).
Draw-based: raw p of the seven (q>ch .0001, y>d .0632 decide "1 of 7"); interval bounds
(ZL .021 to .287, IT2a -.009 to .277, junction -.184 to .118 and -.270 to .052).
Calls: ZL3b mixed, IT2a unlike. The full 89/122/63-row tables are checked and reported but decide
the verdict only through these rows.

Verdict: supported if every deciding value matches under the reviewed code's convention and the calls
follow; refuted if one fails, with a concrete case; undecided if a check cannot run.

## Order of work

1. First pass under the reading above: counts and tables written to results/t1330/pass1/ with sha256.
2. Only then read the reviewed scripts. Convention differences go in the unstated-steps table and the
   numbers are rerun under the reviewed code's convention (pass2). Everything chosen after pass1 is
   labeled as such.
