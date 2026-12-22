## T592: does split share depend on how much text is measured? (plan, fixed before measuring)

### Hypothesis

Split share falls with sample size, and faster for the model scribe than for the manuscript. If so, split share
compared at unequal sizes misranks cells.

### Definition

`scripts/t252_joins.py` lines 13-16, `joins(words)[1]`:

- count every word (a tuple of glyphs) in the sample;
- **common** types are those counted 5 times or more (an absolute count, whatever the sample size);
- **one-off** types are those counted once;
- **split share** = the one-off types that can be cut into two common types, over all one-off types.

It is a share of one-off types, not of all word types. T581 and T590 use it for the manuscript
(`scripts/t550_budget.py` lines 39-41, `C.joins`; `scripts/t588_section_habits.py` line 46) and for generated texts
(`scripts/t489_fusion.py` lines 134-136, through `R.measure`).

### Texts

- Voynich A and B as T581 and T590 load them (`V.U.V`).
- T581 verdict texts `results/t581/<A|B>_seed910..914`.
- T590 verdict texts `results/t590/<A|B>_seed950..954`.

No new text is generated.

### Samples

- Sizes: 1,000, 2,000, 4,000, 8,000 words, and the whole section. A sample is whole pages, cut at the first page that
  brings it to the size or over.
- Page order: from the section's first page.
- Random order: 20 draws. For each text a fresh `Random(592)` shuffles the page indices 20 times; a draw's sizes are
  nested. Texts of one section share the page orders.

### Controls (run first; a failure stops the task)

1. Whole-section split share equals T581's `verdict.json` and `t581.json`, and T590's `verdict.json` and
   `voynich.json`, within 1e-12, for every text.
2. Every text with its words shuffled within each page (`Random("shuffle 592")`, page word counts kept) gives the
   same values as its source, within 1e-12, in page order and in every random draw.

### Rule

- A text set is one of T581 A, T581 B, T590 A, T590 B. Its curve is, at each size, the median over its 5 seeds of
  each seed's median over the 20 random draws. The range is the lowest and highest single value (seed x draw).
- **Size-dependent** if the set's value at 4,000 words differs from its whole-section value by more than 25% of the
  whole-section value. The same test is reported for the Voynich.
- The random-order curve decides, since it is not tied to one part of a section. Page order is reported beside it, and
  any verdict it would change is said.
- **Crossing:** where the set's curve minus the Voynich's changes sign between adjacent sizes, interpolated linearly
  in log2 of words. The whole section sits at its word count.
- **Ratio of slopes:** least-squares slope of split share (points) on log2(words) over the five sizes, set over
  Voynich. Sizes are nominal, the whole section at its word count.

### Abstaining

If a set's text is missing or undecodable, its verdict is not given. Nothing is concluded about why split share
depends on size: the account in the report is a reading of the definition. The counts beside it (common types,
one-off types, split one-offs per size) describe the curves and test nothing.
