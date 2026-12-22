# T876 · Does final m rise two words before line end?

Issue #479 follows F960 and F127, F779 and the pooled rates in F074 and F086.
Test ZL3b-n and IT2a-n separately. Use T442 numeric P loci on ZL A/B pages, treating both
drawing marks and commas as word boundaries. Require at least five tokens, all readable a-z.
Remove the first and the final two words. For n interior words with k ending in m, exchange positions within
each line independently. Test X, the number of third-to-last words ending in m, by the inclusive upper
tail from convolution of Bernoulli probabilities k/n. A reading is positive at p <= .05. Both
positive means supported, neither refuted at gated strength, a split undecided. Report both rates
and expected X. Repeat without commas or drawing marks beside. A null cannot establish a sharp boundary.

## Preflight

Before filing, only unordered margins and synthetic power were computed. Reproduce SHA256 on the
UTF-8 representation of the sorted list of ((page, number), 1, n-1, k) tuples.

| Reading | Lines | Interior m | SHA256 |
|---|---:|---:|---|
| ZL3b | 3358 | 156 | 135c2ae6a822965ee1b19afebb4979384f6d11232d2ad336b1d94d60ecdf8349 |
| IT2a | 3528 | 176 | c2578623a07c298612579d912a7ed86e1d516a1469515a83eb34a6b6581ae589 |

## Gate

Test both gap marks, unreadable exclusion, the five-word minimum, removing the first and both final words, exhaustive permutations, and a deliberate
off-by-one. Stop on any mismatch. Use Random(876), ZL then IT, drawing from pooled exact integer weights
under uniform exchange and a tilt by 2^X. Each reading must pass both arms.

| Arm | Exact call probability | Calls in 200 |
|---|---:|---:|
| Uniform | <=.05 | <=16 |
| Twice the odds | >=.80 | >=160 |

If a bound fails, report untestable and stop before either positional comparison. Commit all controls
before scoring.
