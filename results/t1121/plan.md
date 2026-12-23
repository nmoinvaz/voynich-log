# T1121 · Recount F908

Issue #724. Before scoring, freeze the ZL B line-break comparison and commit
passing synthetic checks. No other arm, IT2a, original gate, or solver.
Last solver revision 73d38a1c. Read only DATA/ivtff/ZL3b-n.txt.

I did not write T823 or T817. I saw the T823 plan and results including
score.json. I inspected the T806 and T817 conventions for T1112 (T825).
My T883 and T1017 inventories included T823. I worked on lengths in T667
and drawing gaps in T793. The blind part concerns only T823 reset steps.
After committing the toys, inspect that file for missing conventions only.
Count each omission as a plan defect. Use a fresh standard-library reader
and permutation routine with no reviewed imports.

Keep neighboring nonempty P lines of a page with no explicit intervening
paragraph break. At least three words above, two below. The previous line's
last junction must be certain and gap-free. Use the readable penultimate
and final word above and first word below. Count ch, sh, four compound
benches and numbered escapes as units. Use first variants, remove braces
and apostrophes, retain unreadable slots. Page-center readable lengths and
subtract their pooled position means. First and last precede penultimate,
then use the index. Exchange within page and role on 999 draws.

W uses the upper last two. X uses the upper last and lower first.
Compare scaled mean products less the null means. Use one-sided upper
tails. Report exact stream reproduction separately using the published
unrounded statistics and tails. No adjusting seeds.

| Quantity | Target | Tolerance |
|---|---:|---|
| Pairs | 1693 | exact |
| W | .011 | three sample SDs of the scaled W null divided by sqrt(999) |
| X | −.008 | same using X |
| W p | .34 | 3 sqrt(p(1-p)/999) with own p |
| X p | .64 | same with own p |

Support if all match and W p exceeds .05. Refute on a miss. Undecided if
the comparison cannot run. T823 remains undecided. Require exact toy tests
for breaks, boundaries, positions, residuals and positive W and X. Make
the comma exclusion fail under mutation.
