# T747 · Do full paragraph-final lines end like crowded lines?

[Plan](plan.md) · [Tables](tables.md) · [Reproduction](repro.md) · [Counts](counts.md) · [Gate lock](gate_lock.txt)

**Untestable.** The fixed gate planted odds 1.5 of a crowded ending on full final lines. In ZL3b B (the deciding sample) the test detected it in 4 of 20 copies; 16 were needed. IT2a B: 5 of 20. Sample A: 2 of 20 in both readings. No observed odds were computed, for either reading or for the marked-against-unmarked split.

The cause is the count. ZL3b B has 51 full final lines with a readable last word, against 421 short final lines. Only 49 of them share a page and word count with a middle line. At those counts an odds ratio of 1.5 cannot clear 1.

An exploratory gate with strata by page only (added after the fixed gate failed) gives 6 of 20 for ZL3b B, 9 for ZL3b all pages and 7 for IT2a all pages. It also fails.

Reproduction: through this script's loader the F086 table gives 7.9% and 23.6% on 381 and 1,341 lines, equal to a rerun of `t089_end_forms.py` on this checkout. F086's logged 7.7% and 23.5% on 378 and 1,353 lines differ by 0.2 points.

![Gate detection](t747.svg)
