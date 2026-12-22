# T856 · Independent recount of T841 and T850

Written before any check. Reads only `results/t841` and `results/t850` plan.md, README.md and the
frozen CSVs, plus `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`. The recount shares no code with the
reviewed scripts. Reading those scripts for review comes after the recount is scored.

## Hypothesis

T841's pooled reductions (ZL3b 33.9%, IT2a 34.1%) and T850's lag-two reductions (ZL3b 25.9%,
IT2a 24.1%) follow from their stated rules.

## Favored over the strongest alternative

The strongest alternative is that a loader or counting error produced the published numbers
(a bridged break, a mis-sized glyph unit, set-ordered pairs, an off-by-one in the thinning).
An independent reading of the prose rules matching every table to 3 decimals favors
the stated-rule reading. A match cannot rule out an error shared through the prose rules.

## Rules reimplemented

* Page map: pages whose ZL3b header has `$L=A` or `$L=B`, used for both readings.
* Lines: loci whose type letters are `xP`, in file order, per page.
* Units: strip `<...>` tags; `[a:b]` keeps `a`; `{xyz}` keeps its contents; `.` `,` removed;
  `@N;` codes and other non-letters count one unit each; letter runs split with
  cth|ckh|cph|cfh|ch|sh|single letter. Spaces ignored.
* Paragraphs (T794 explicit): new paragraph on page change, a line with `<%>`, or the line
  after one with `<$>`.
* T841: drop first and last line; keep if at least 4 interior lines; reject if any interior
  line is empty. S = mean |difference| of adjacent interiors. E = sum over paragraphs of
  2·(sum of pair differences)/n, divided by edges. Exact fractions. R = 100(1 − S/E).
* T850: take paragraphs from `samples.csv` (page, first, last), thin to interior positions
  1,3,5,... (parity 0) or 2,4,6,... (parity 1), at least 4 retained, consecutive retained
  pairs only. E weights each paragraph's all-pairs mean by its pair count.
* Own shuffle test: 9,999 within-paragraph shuffles, own seed, lower tail with ties, (k+1)/(N+1).

## Checks (checks.csv)

| ID | Check | Pass |
|---|---|---|
| C1 | T841 paragraph list per reading (page, first, last) equals paragraphs.csv | identical |
| C2 | Interior line lengths per paragraph equal paragraphs.csv | identical |
| C3 | Pairs, S, E, R pooled and by A/B equal score.csv to 3 decimals | all |
| C4 | No T841 pair crosses a page, `<%>` start or `<$>` end; none includes first/last line | none |
| C5 | Own p from fresh shuffles ≤ .05 and exact E within 0.5% of the mean of my draws | both |
| C6 | Stored draws.csv: tail count, mean vs exact E | matches score.csv |
| C7 | T850 sample paragraphs (page, first, last) all appear in my T841 list, `full` equals interior count | all |
| C8 | T850 pairs.csv rows equal my pairs (positions, lengths, differences) | identical |
| C9 | T850 pair gap is exactly 2 interior positions; no adjacent lines; none crosses a break | none |
| C10 | T850 pages, paragraphs, pairs, S, E, R both parities equal score.csv to 3 decimals | all |
| C11 | Own p for T850 ≤ .05 | both |
| C12 | Static read of the scripts for set iteration and off-by-one (exploratory, after C1–C11) | notes |

## Decision

Supported if every check passes. Refuted if any fails with a concrete case (file:line).
Undecided if a check cannot run. Any glyph-rule variant tried after seeing a mismatch is
labeled exploratory and does not rescue a failed check.
