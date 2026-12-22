# T643 · Does q stand above ch within the same paragraph? (#252)

The synthetic feasibility check below precedes this plan as requested. No
manuscript counts or inventory checks were run. T639 lacked power to compare
two ratios. This follow-up pools sections in advance of testing a new null.

| Toy page | Mean F | Twice mean rounded | Maximum F | Planted F |
|---|---:|---:|---:|---:|
| Mixed lengths | 3.333 | 7 | 5 | 5 |
| Three long paragraphs | 0.750 | 2 | 3 | 2 |
| Fixed boundary pairs | 3.500 | 7 | 4 | 4 |

All possible arrangements on the toy pages agree with direct enumeration.
Both plants reached their targets on all draws. The target can exceed the
maximum because some pairs are fixed. The second plant below always exists
because the ordered example belongs to its set of possible arrangements.

## Sampling and test

Load ZL3b-n and IT2a-n as T636, import its roles, and keep each paragraph's
first, second and last lines in place. Only lines classified middle can move.
Count a paragraph as movable when at least two lines can exchange. Also give
the number whose forward or reverse count can change. Retain all adjacent
pairs within paragraphs, including those with fixed positions. Let F count
q directly above ch and R the reverse. D = F minus R. Pool Currier A and B
within each reading. The readings describe the same pages.

Compute the exact joint distribution of F and R under uniform independent
permutations within each paragraph. Collapse every other opening to one class.
All orders of the three classes have equal multiplicity within a paragraph.
Count suffixes recursively by previous class, remaining inventory and fixed
last class, including the fixed first edge separately. Convolve across
paragraphs. Use inclusive upper tails for F and D, including ties.

## Controls first

Use Random(643) afresh per reading. For 20 trials shuffle only middles and
check the unplanted text. Reorder these middles uniformly conditional on F
equal to the nearest integer to twice its expectation (half up), capped at
the largest attainable count below or at this target. For the neighbor
control, instead condition only on F + R equal to the planted total in that
trial. Sample by exact numbers of completions. This preserves fixed lines
and each paragraph's inventory without favoring a direction among permissible
orders. Require every realization to reach its target.

Require both p < .01 for an ordered call. Require at least 18/20 such calls
on ordered plants and at most 1/20 each for random neighbors and unplanted
texts per reading. Withhold a failed reading and any joint verdict that
needs it. Exit nonzero for a failed control. Also report the conditional
probability of an ordered call at the planted F by exact summation.
Keep enumeration, tail and neighbor-count errors runnable.

Order requires both readings called ordered. Neighbors without order requires
p(F) < .01 and p(D) > .05 in both. Clustering only requires p(F) > .05 in
both. Otherwise mixed. Show sections separately only as descriptive counts
for passing readings. An order effect alone cannot establish meaning.
