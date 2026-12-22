# T679 · Concentration of opening words

Fix before counting. Apply [#282 and its control clarification](https://github.com/nmoinvaz/voynich-log/issues/282).
Use [T658's seven replicated directed classes](../t658/README.md), in order
y→o, y→d, o→q, d→q, s→q, q→ch, q→sh. Keep T644's retained paragraphs
and first readable EVA words, T658's class mapping and T637's rendered
GC2a. Check the complete paragraph streams and all seven whole-paragraph
counts against T658 before excluding first lines. Use adjacent later lines
only, starting with line two above line three. Include the last line and
count overlaps. Pool A and B for scoring. Report coverage by section.
ZL3b-n decides. IT2a-n and GC2a are descriptive.

## Null and decision

Exchange whole opening words without replacement across the book within
Currier section, T636 paragraph role (only, first, last, second, middle
in priority order) and opening class. Include lines outside the seven
pairs in the donor pools. Each line gets a single assignment even when it
participates in two pairs. Sort words in each pool before shuffling. Use
10,000 independent draws from Random(679), restarted per reading and null.
Reuse permutation indices on the same slots, including the controls with
changed word counts. A plant changes the inventory passed to the null.

For every draw and the observed data rerank all ordered word pairs by count.
Break ties by EVA spelling. Divide the top ten counts by all eligible edges.
Use linearly interpolated percentiles. Formula if strictly above the 99th
percentile and at least 0.5. Otherwise spread if within the inclusive central
95% or at most 0.3. Otherwise mixed. Give the inclusive upper tail with one
added to numerator and denominator.

Also rank positive observed minus expected counts. Divide the top ten
positive differences by all positive mass. Mark undefined at zero mass.
Compute each expectation exactly in principle by summing edge counts per
pool pair times both word frequencies. The two endpoint pools are always
distinct. Show this secondary share and its shuffle comparison under the
same criteria. Only the raw share decides.

## Controls before observed word-pair scores

Check role assignment, overlaps, the accelerated top-ten calculation and
expected counts against invented paragraphs and exhaustive small inventories.
Keep deliberate errors runnable. In each reading generate twenty fresh
shuffled controls using Random(1679), with no observed word assignment.
At most one unplanted control may be called formula. On each shuffled base
sample 60% of eligible edges without replacement, rounding halves up.
Replace both endpoint words by a reserved invented type for that class,
one fixed type per class, so shared endpoints remain consistent. Count all
affected edges, including incidental overlaps. Score against permutations
of the changed inventories. Require formula in at least eighteen of twenty
runs. Stop before observed scoring on any failed control.

For the original sensitivity check use a separate Random(2679) and the
same bases. Place a single invented word pair on 20% of all eligible edges
within the most frequent eligible directed class pair, ties by the order
above. If that class lacks capacity report infeasible. Score feasible
plants against their own changed margins and report calls without gating.
Show all trials. These strong plants test the classification procedure,
not power against arbitrary word formulas.
