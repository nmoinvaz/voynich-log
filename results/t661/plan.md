# T661 · Do adjacent opening pairs form longer runs? (#270)

Fix before counting manuscript runs. Use T643's pooled A and B paragraphs
through T644's loader with T637's GC adapter. Follow T658's twelve classes,
including ckh, cth, cph and cfh in their respective gallows classes.
The seven directed pairs are y above o, y above d, o above q, d above q,
s above q, q above ch and q above sh. Count all consecutive triples whose
two edges are on that list. Report consecutive quadruples with three such
edges beside them. Overlaps count. Never cross a paragraph boundary.

## Uniform pair-preserving sampler

Hold each paragraph's first, second and last lines fixed. Retain its own
entire directed adjacent-pair table, including repeated classes. Remove
the fixed first edge. Shuffle each class's remaining successor list with
independent random exchanges. Starting at line two, consume one outgoing
edge at each step. Reject incomplete walks. Each legal string determines
one set of ordered successor lists. Repeated successors have the same
factorial multiplicity for every legal string, so accepted strings are
uniform. Assigning physical lines within a class also has constant
multiplicity. For at most 512 legal strings, enumerate them once and
sample by uniform index. Validate endpoints and the complete pair table
of every generated string, including every entry of an indexed sample
space. Use no walk from a previous draw as a starting state.

Compare exhaustive middle permutations with trail enumeration on invented
paragraphs. Force the outgoing-list sampler even for the small examples.
On 10,000 independent draws per nontrivial example require every frequency
within five binomial SDs and the fraction of successive identical draws
within .03 of the exact chance rate. Check deliberate edge and mixing
errors. On each reading generate two independent streams of 5,000 draws
(Random(661) and Random(1661)). Report the two means and lag-one
correlations for triples. If variance is positive require absolute
correlations below .08 and mean difference below five standard errors of
the difference. Report the number of paragraphs whose order can change
and how many can change the triple statistic.

## Controls before manuscript scoring

Apply the [coordinator's clarification](https://github.com/nmoinvaz/voynich-log/issues/270).
Use the actual per-paragraph tables, without computing the observed run
total. For each reading generate 20 independent uniform draws for the
pairs-only control. The seven pair counts must be identical in every draw.
Require at most 1/20 upper-tail detections at p < .01.

For the positive control draw uniform orders conditional on the pooled
triple count nearest to its conditional mean plus 26, rounding halves up.
If infeasible, take the largest attainable excess at or below that target
reached in at least 18/20 draws. Report the achieved excess and its size
in null SDs. Below three SDs is untestable. Use exact paragraph count
distributions to find support and sample the per-paragraph allocation by
numbers of completions. Sample each local order uniformly conditional on
its allocated count. Require 18/20 detections at p < .01. Because the
planted total is fixed, this checks feasibility and separation at that
total. It does not estimate power for an arbitrary ordering mechanism.
Use Random(2661) for controls. Validate exact support on invented examples
against direct permutations and compare simulated and exact null moments.

Use inclusive upper tails with one added to numerator and denominator
on the 10,000 reference draws. Stop before observed scoring if controls
fail. Runs requires p < .01 in both ZL3b and GC2a. Pairs only requires
p > .05 in both. Otherwise mixed. IT2a and four-line counts are descriptive.
The readings share pages and the pair selection used these openings.
