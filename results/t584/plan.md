# T584 plan: do the scribal hands differ in coupling and split share?

Written 2026-12-22 before any scoring. Script: `scripts/t584_hands_coupling.py` (scoring), `scripts/t584_report.py` (tables, SVG).

## Hypothesis

A and B wanted different scribe settings three times (T572, T578, T580). If the hands inside a Currier
language also differ in junction coupling (edge excess) and split share, a 15th-century scribe model needs
one habit set per hand, since the unit of fit would be the hand's pen and not the section.

## Units

Hand from ZL3b `$H` (`t459_hands.page_info`, default path overridden as in T563), language from `$L`,
text from `t130_133.zl_lines`, the loader behind `SC.structure`. A unit is a (hand, language) cell, so a hand
that wrote in both languages is not pooled. Hands `@`, None and unset are not hands. A unit needs >= 3,000
tokens. Pages stay in source order, lines stay whole.

Known before scoring (token counts only, no measure): 1 A 10,447 tokens (112 pages); 2 B 10,773 (46);
3 B 10,893 (28). Hand 3 in A has 747 tokens and drops out. Consequences, fixed now:

- Currier A has one hand over the floor. It has no within-language pair, so A cannot give "differ" or "alike".
- Currier B has one pair, hand 2 against hand 3.
- Hand and section are confounded in B: hand 2 writes mostly the bath section (6,226 of 10,773), hand 3
  writes almost only the recipe/stars section S (10,361 of 10,893). No section-matched pair exists above the floor.
  A difference between 2 B and 3 B is therefore a difference between a hand-plus-section pair. It cannot
  separate the pen from the topic. This is the strongest alternative to "hands differ".

## Measures

Per unit, on all its tokens:

- Edge excess: `gates.edge_excess` (within lines, 20 shuffles, seed 0).
- Singleton share: `gates.singleton_share`.
- Split share: `t252_joins.joins(words)[1]`, T544's measure: share of hapax types that are two words each used >= 5 times.
- Types per 10k at a matched count: tokens subsampled without replacement to the smallest unit's token count
  (200 draws, scaled by 10,000 / count, as `scorecard.traits`), mean of the draws.

Bootstrap 90% interval over pages: resample a unit's pages with replacement, 1,000 draws, seed 584, 5th to 95th
percentile. Edge excess inside the bootstrap uses a vectorized copy of the gates estimator (same pairs, same
excess over shuffled second members, 20 shuffles, numpy RNG), checked against `gates.edge_excess`. Types per 10k
in a draw: one subsample of min(smallest-unit count, draw tokens) tokens from the draw.

Known weakness, kept as registered: a page drawn twice repeats its words, so bootstrap singleton share and
split share sit below their point estimates. The interval width is still the registered one. The report lists
bootstrap medians beside the point estimates.

## Rule (fixed)

- Hands differ: two hands of one language have non-overlapping 90% intervals on edge excess or on split share.
- Hands alike: every within-language pair overlaps on both.
- Both languages are reported; a language with fewer than two hands is reported as untestable.

Verdict: favored if B differs (with controls passing and the positive control detecting); refuted if B is alike;
undecided if the positive control cannot see a known difference; control-failed if any control fails (the
Voynich hands are then not scored). Because A has no pair, a favored or refuted verdict covers B alone, and
a favored verdict also carries the section confound above.

What favors the hypothesis over the alternative: none within this data. A non-overlap in B fits both "two pens"
and "two topics". What refutes it: overlap in B on both measures with the positive control detecting.

## Controls (run first, output kept)

1. Loader: pooling every page of language B (A) with this script's loader reproduces tokens, `gates.edge_excess`,
   singleton share and `joins` split share stored for Voynich B (A) by T544 (`results/t544/t544.json`), to 1e-9.
2. Vectorized split share and singleton share equal `joins` and `gates.singleton_share` exactly on every unit and
   on pooled A and B. Vectorized edge excess is within 0.01 of `gates.edge_excess` on those texts.
3. Registered control: split each unit's pages at random into two halves, 100 splits (seed 5840). Bootstrap each
   half (1,000 draws). The two halves' intervals overlap on >= 95 of 100 splits, for edge excess and split share
   separately, in every unit.
4. Positive control (added before running): 1 A against 2 B, the known section difference (A edge .138 and B
   .250 at T544), has non-overlapping intervals on edge excess. If this fails the overlap rule is too blunt
   and a B overlap is undecided.

## Exploratory (labeled as such, decides nothing)

- Bootstrap interval of the 2 B minus 3 B difference for edge excess and split share.
- Sections inside a hand as a scale for hand-sized spread: 2 B bath against 2 B other sections; 1 A herbal against
  1 A pharma. Sub-units below 3,000 tokens are allowed here.
- Singleton share and types per 10k with their intervals, described but not in the rule.

## Amendment (after seeing run 1 of the controls)

Control 3 failed as registered in run 1: hand 3 B split share overlapped on 10 of 100 splits. The cause was NaN
intervals: a page bootstrap can draw every page twice, leaving no word used once, so split share is 0/0 in that
draw and the percentile of the draws became NaN. Run 2 drops undefined draws and reports their count. This was
decided after seeing the failure. The verdict below is therefore reported as control-failed under the rule as
registered, with the amended run's numbers shown as exploratory.
