# T553 plan: revise the tables without raising h2

Issue #169. Written and committed before any T553 text was generated or scored. Registered single setting, no grid.

## Hypothesis (the scribe's process)

He is T535's cipher scribe. At each new quire he copies his tables and alters some entries inside, keeping the first
and last glyph. For the new glyph he looks at what is already on his sheets and writes the glyph his hand usually
writes after the one before it. Drift needs new spellings, not unusual glyph pairs.

## Known before the run

T535's saved runs (`results/t535/t535.json`): B h2 (characters) is 2.187-2.283 with revisions and 2.145-2.155 with
r 0 (seeds 610-612). The bar, 2.146, is at or below the r 0 level. To be favored, the revised tables must therefore
end no higher in h2 than tables that were never revised. Refuted is the likelier outcome. The run still shows how
much of the revisions' h2 cost the pair rule removes.

T535's draw is not uniform. `t512.revise` draws among the legal edits by how many entries already hold the result,
and uniformly only when no entry holds any of them (86-95 of 122-139 edits in B).

## Draw rule, fixed

- Candidates: T535's, unchanged (T530 edge-keeping, strict, legal pairs, no shared spelling).
- Pair: left only. For a candidate, the first position i where it differs from the old spelling gives the pair
  (glyph i-1, glyph i) of the candidate. A substitution or insertion gives (left neighbor, new glyph); a deletion
  gives (left neighbor, the glyph that now follows it). The pair (new glyph, right neighbor) is not counted.
- Count: how often that adjacent pair stands in all entries of the tables he is copying from (the previous
  quire's: every table and column, each entry once, not weighted by card).
- Floor: weight = max(count, 0.5).
- Draw: the pair weight multiplies T535's weight (entries holding the result, or 1 for every candidate when none
  holds any). When all candidates have the same pair weight, the draw is T535's own, call for call.

The multiplied form is what lets uniform pair weights give back T535 exactly, as the issue's control requires.

## Controls, run first

1. With every pair weight 1, the hooked code reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
2. r 0, seeds 730-734, A and B: no text has drift (rho >= .1 with p < .01).
3. T518's classifier controls pass (T535's measure uses it).
4. On every verdict text: tables share no spelling, every entry keeps its first and last glyph, and the reader
   recovers at least 99% of the plaintext letters.

Any failure: control-failed, and nothing is scored against the Voynich.

## Decision rule (issue #169), seeds 730-734, A and B

- **favored**: median B h2 (characters) <= 2.146; drift matches (`scorecard.match`) on 5/5 seeds in A and in B;
  median split share not below T535's median (seeds 610-614) in A or in B; median T448 misses <= 2 in A and in B;
  reader >= 99% on every text.
- **refuted**: median B h2 (characters) > 2.146, or drift lost, meaning it matches on fewer than 3 of 5 seeds in
  either section.
- **undecided** otherwise.

## Descriptive arm, decides nothing

`replace`: the pair weight alone, without T535's held-count weight, on the same seeds. It is the other reading of
"drawn in proportion to the pair". Its figures are reported beside the verdict arm and cannot change the verdict.

## Also reported

Per seed and section: the 12 T448 traits, h2 in characters and glyphs, drift rho and p, split share, singletons,
types per 10k, edge, edits per quire, reader accuracy. T535's h2 on its saved texts, computed by the same code.

## Abstaining

Seeds are not replaced or added. A seed that writes no text (no unambiguous spelling) is control-failed. Anything
chosen after seeing results is labeled exploratory.
