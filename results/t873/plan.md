# T873 · Later-line y and t openings by line subtype

Issue #476 follows T322, T632 and T685. Test ZL3b-n and IT2a-n separately with ZL A/B page
assignments. Use T442 numeric P0 and P1 loci, rejecting duplicates. Exclude @ and <%> starts.
Use both <-> and <~> as boundaries. Require at least two tokens and a first token matching [a-z]+.
Never promote the second word. A positive is an opening y or t. Retain pages with both subtypes.

For each page fix the two subtype counts and total positives. Exchange subtype within page and
convolve independent hypergeometric counts for the inclusive lower tail of X, positives on P1.
Show both shares, X and expectation, and a sensitivity excluding internal drawing gaps before page
selection. A reading supports attenuation at p <= .05. Both positive means supported, neither means
refuted at gated strength, one means undecided. This concerns file subtypes, without assuming physical
coordinates.

## Gate

Reproduce T322's stacked and displaced pair counts with its original reader before loading these
samples. Test both paragraph start markers, bad first token, both gap symbols, an exhaustive
two-page distribution and a deliberate error. Stop on fixture failure. Save pooled margins only.
Random(873), ZL then IT, with exact integer sampling. Use the number of P1 negatives for the upper
tail equivalent to the lower tail of X. The fourfold tilt on negatives is proportional to 4^(-X).

| Arm | Trials per reading | Required calls |
|---|---:|---:|
| Uniform | 200 | <=16 |
| Fourfold tilt | 200 | >=160 |

Failure of either bound in either file makes this untestable. Commit the gate before observing any
split. No descriptive split after a stop.
