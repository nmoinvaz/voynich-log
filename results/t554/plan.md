# T554 plan: the scribe revises his tables per sheet, not per quire

Issue #170. Written and committed before any T554 text was made or scored.

## Hypothesis (the scribe's process)

The cipher scribe of T535 takes a bifolio from a stack, fills all four pages, and revises his tables before he takes
the next one. The stack is not in binding order. The two leaves of a bifolio then share tables, plaintext and habit,
and should be alike, as in the Voynich. Drift, junction coupling and reading should survive.

## Can the evidence go both ways?

Yes, with limits. The partner excess or drift can fail. But this is not blind: T303's loose-sheet scribe, with no
tables at all, already lands at -9.3 to -15.9 from writing order alone. A pass on partner excess therefore need not
come from the tables. The "stack" arm below separates the two.

## Fixed design

- **Sheet map.** A sheet is (quire `$Q`, bifolio `$B`) from the ZL3b page headers, T303's `t300_nest2.layout`.
- **Stack order.** Quires in binding order. Sheets shuffled within each quire with T303's code and
  `random.Random(seed)`, `seed` being the text's seed, so A and B see one stack. Within a sheet: first-half leaf then
  second-half leaf (`$F`), recto then verso, foldout panels in binding order. Pages under 30 words, which T303 put
  first in the quire, stay with their sheet.
- **Writing.** Plaintext, cards, habit memory and join choices run in stack order. The text is put back in binding
  order before it is saved or scored. A and B are separate runs, as in T535.
- **Revisions.** One before each new sheet, carried forward along the stack. The section keeps T535's total number of
  edit draws: T = (quire runs - 1) x round(.05 x entries in a column), per column. Revision i of n - 1 (n sheets) makes
  floor(i T / (n-1)) - floor((i-1) T / (n-1)) draws per column. This is r of about .021 (B) and .019 (A) per sheet.
- **Everything else** is T535's: s 2, edge-keeping strict revisions, h .4, f .08, m .25, q .70 (B) and .50 (A), Latin
  Bible (`vx.bible`, the first 60,000 words, Genesis on). `t535_combined_edge.py` and T303's scripts are imported,
  not edited.
- **Seeds** 740-744, A and B. One book per seed is A plus B.

## Measures

- Partner excess and nesting slope by T303's code (`analyse`, `D2`, `groups_for`, `slope`), A and B sheets pooled,
  on each page's generated words.
- Voynich interval for the partner excess: **-16.59 to -7.72** around -12.12. T303 does not compute it. Its plot
  (`t303_plot.py`, `VCI`) takes it from T301 (`results/t301.md`), a 2,000-draw bootstrap over 30 sheets of the same
  measure.
- Drift rho, the 12 T448 traits, `gates.py` gates, edge, reader accuracy, per seed and section. T535 seeds 610-614
  are scored on their saved texts; their traits and reader figures come from `results/t535/t535.json`.

## Controls, run first

1. T303's three writing orders, rerun, match `results/t303.md` (the points in `t303_sheet_map.svg`).
2. The Voynich's own pages, passed through this script's page mapping, give -12.12 and +1.689, and T301's bootstrap
   gives -16.59 to -7.72.
3. Per-quire revisions in binding order, through this script's code path, reproduce T535 B seed 610 (lines and
   layout) byte for byte.
4. The reader recovers at least 99% of the letters on every verdict text.

Any failure: control-failed, and no verdict is scored.

## Decision rule (issue #170, numbers fixed here)

- partner: excess inside -16.59 to -7.72 on at least 3 of 5 seeds;
- slope: below +6.47 (T303's lowest nesting-order run) on every seed;
- drift: the T448 drift trait matches on at least 3 of 5 seeds in A and in B;
- misses: median T448 misses at most T535's, B 1 and A 2.

**Favored** if all four hold. **Refuted** if partner fails or drift fails. **Undecided** otherwise.

## Descriptive arm (decides nothing)

"stack": T535's per-quire tables, written in the same stack order, same seeds. It shows what writing order does without
sheet revisions.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.
