# T1508 plan: recount T740

Issue 1111. Committed before any count. Python 3.14 standard library, one process at nice 10.

## Read before this plan

results/t740/ (reports, plan, tables, JSON, logs), results/t735/ (report, plan, tables, control),
the T735, T740 and T1508 task rows, findings F830 and F832, and the findings rows that cite T735 or T740.
Because these do not state the whole rule, the docstrings (only) of the t740, t735, t731, t727, t723,
t711 and t680 scripts were printed. They state no parse step. The IVTFF files were inspected for
tag and character inventories.

## Count

For ZL3b-n and GC2a-n: eligible lines and gaps, doubtful marks, first/final/middle roles, marks on
each role against the page exchange expectation M*Nf/N, the ratio, page-bootstrap interval,
10,000-exchange check, the thinning gate, section A and B rows, final lines split at the page median
word count, the decision, and T735's inventory table.

## Parse (blind reading)

1. Page headers give Currier language ($L) from ZL for both readings. Loci with type P* are
   paragraph lines. The frame is ZL's; GC lines match on page and line number.
2. In a line remove <%>, <$> and <!...> comments. <-> and <~> are drawing breaks. Take the first
   reading of [a:b]. Keep the letters inside {...} and drop the braces and apostrophes.
3. Split at drawing breaks, then at '.' into groups, then at ',' into pieces.
4. A group is readable if nonempty pieces exist and it holds no '?', '*' or @nnn; code. ZL groups
   must otherwise be a-z only. GC groups may hold any other v101 glyph.
5. Gaps: each comma inside a readable group (a mark), and each period between two adjacent readable
   groups on the same side of a drawing break (unmarked). No gap across a drawing break.
6. A line is eligible with at least one gap. Missing GC lines are left out of GC.
7. Roles, before exclusions and per reading: a paragraph starts at a page change, at <%> or after
   <$>; its first and last lines are First and Final. Single-line paragraphs have no role.
8. Word count is the number of '.', ',' and drawing-break separated words. The page median is
   statistics.median over eligible lines; long is at or above it.
9. Pages are those with an eligible line, in file order.

## Draws

- Exchange: Random(740) once per reading, pages in order, 10,000 samples of M slots among N per page.
  All groups and subsets share the draws. SD is the sample SD; lower p is (hits+1)/10001.
- Interval: Random(740) restarted per row, 2,000 resamples of all pages with choices; linear
  2.5th and 97.5th percentiles; undefined draws dropped and counted.
- Gate: Random(740) per reading, 20 copies; per page sample M slots, then keep each final-line mark
  if random() < .8. The unthinned control is the same placement before thinning. Page totals are
  recomputed. Detected means upper end < 1. Testable needs 16 of 20 in both readings.

## Tolerances

- Exact (pages, gaps, marks, empty draws, inventory): equal.
- Exact printed values (expected, ratio): my value rounds to the printed value (|diff| <= half the
  last printed digit).
- Interval end: |diff| <= 4*sqrt(2)*SE + half the last digit, SE = (Q(p+s)-Q(p-s))/2 of my bootstrap
  distribution, s = sqrt(p(1-p)/2000), p = .025 or .975.
- Simulated mean: 4*sqrt(sdT^2/10000 + sdO^2/10000) + .005. Simulated SD: 4*sqrt(sdT^2/19998 +
  sdO^2/19998) + .005. Lower p: 4*sqrt(SE_T^2+SE_O^2) + .00005, binomial SE, pooled SE when a p is
  0, 1 or 1/10001 (or 10000/10001, 1.0) in either run.
- Gate counts: 4*20*sqrt(SE_T^2+SE_O^2) + .5, SE = sqrt(p(1-p)/20), pooled
  pbar=(hT+hO+1)/42 when either count is 0 or 20.
- If the target code's draw counts differ from the above, the code's counts enter the formulas.

## Deciding rows

Every value in the gate table and in the "Marks per gap" table of results/t740/tables.md (pages,
gaps, marks, expected, ratio, low, high, empty), the F832 and hypothesis values, the largest and
smallest facts they assert (testable in both readings), and the decision (room effect if both
pooled final intervals lie below 1; gap count only if both include 1; else mixed). The exact mean of
the exchange table is deciding. Simulated mean, SD, p, the README's 0.19 and T735 inventory rows are
diagnostics, not deciding.

supported: every deciding value matches and the gate outcome and call follow. refuted: a deciding
value fails. undecided: a check cannot run. After the blind pass the reviewed code is read; each
unstated step is listed in unstated.csv and the verdict is judged under the code's convention.
