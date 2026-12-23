# T1594: recount of T654 (#1197)

Committed before any count. Python 3.10.0 standard library, one process, below-normal priority.
Solver hash 73d38a1c, not used.

## Sources and exposure

Read before this plan:

- T654's report, plan and tables; T653's report and plan; the T632 report.
- The T654, T653 and T632 task rows and F734.
- Outside the listed sources: `results/t442/sources.md`, the T637 plan and report, the keys of
  `results/t442/t442b_tables.json`, the T796 row and finding, closing comments on #263, #435, #808
  and #943. The target values are therefore known to me.
- My own handover notes on T1340 (recount of T653), T1256 (recount of T632) and T1197 (recount of
  T637). They record parse conventions fitted from those tasks' code. The first pass uses them, so
  it is not blind to T653's or T632's conventions.
- Earlier sessions read coords.py, fold.py and the T405, T119, T056, T560 and T387 code.

`t654_endpoints.py`, `t653_agreement.py`, the t632 scripts, `vx.py` and their imports stay closed
until the first pass is pushed. No t1340 or t1256 script is imported.

## First-pass conventions

1. Lines: P loci on `f<n>r|v` pages, language from `$L`, matched by page and line number.
2. Tokens: comments removed; `<->` and `<~>` split; `[a:b]` gives a; braces dropped, letters kept;
   `.` and `,` split. Readable means `[a-z]+`.
3. GC: each character or `@nnn;` mapped by the stored pooled GC table; unmapped gives `?`.
4. First glyph: `cth ckh cph cfh ch sh`, else one letter.
5. Included: equal nonzero word counts, word 1 readable in all three and at least one later word
   readable in all three. Excluded: every other ZL A or B line.
6. Ends: word 1 and each reading's own last word, all six readable.
7. Controls: ZL lines with both ends readable; openings mix = first glyphs of those lines by section;
   `round(.05 * n)` positions, `Random(654)`.
8. Bootstrap: `Random(653)` per row, 2,000 draws, pages in ZL file order,
   `choices(range(n), k=n)`, linear percentiles.
9. T632 shares: later lines of T632's ZL paragraphs, `<~>` joins, opening = first readable word.

A step the reports leave unstated takes the reviewed code's convention. It is read after the first
pass is pushed, listed in the README's unstated-steps table, and the values are judged under it.
If the values need the loader as it ran on 2026-12-22, both loaders are reported.

## Tolerances

- Counts (lines, pages, tokens, hits, totals): exact.
- Exact percentages, gaps and relative changes: within half a unit of the last printed digit.
- Bootstrap bounds: |own - logged| <= 4 * sqrt(2) * SE + half a unit of the last printed digit.
  SE is the SD of that bound over 100 further runs of 2,000 draws each.
- Control min and max gap: the same rule, SE from 200 further batches of 20 trials.
- Control pass counts: |p_own - p_logged| <= 4 * sqrt(2 * pbar * (1 - pbar) / 20), with
  pbar = (hits_own + hits_logged + 1) / 42.
- The draw counts above (2,000 and 20) are the stated ones; if the code ran others, use those and
  report both.
- Hash seeds 0 to 4 (`python -B -s`): values expected identical. If not, judge by the spread.

## Deciding rows

- Excluded pooled row: pages, lines, single, first, last, both shares, gap, both bounds, call.
- Excluded line count 2,148 and both-ends-in 1,905.
- Gates: T653 included count 1,876; ZL self-agreement perfect; opening control drop >= 4 points in
  20/20; all-position control |gap| < 2 in >= 18/20; included first-minus-last gap positive.

Every other value in `tables.md` and the report is checked under the same tolerances and reported,
but does not decide.

supported: every deciding value matches and the gates and the call follow. refuted: one fails, with
a concrete case. undecided: a check cannot run.
