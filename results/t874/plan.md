# T874 · Does final m rise one word before line end?

Issue #477 follows F127, F779 and the pooled rates in F074 and F086.
Test ZL3b-n and IT2a-n separately. Use T442 numeric P loci on ZL A/B pages, treating both
drawing marks and commas as word boundaries. Require at least four tokens, all readable a-z.
Remove first and last words. For n interior words with k ending in m, exchange positions within
each line independently. Test X, the number of penultimate words ending in m, by the inclusive upper
tail from convolution of Bernoulli probabilities k/n. A reading is positive at p <= .05. Both
positive means supported, neither refuted at gated strength, a split undecided. Report both rates
and expected X. Repeat without commas or drawing marks beside. No physical coordinate assumed.

## Preflight

Before filing, only unordered margins and synthetic power were computed. Reproduce SHA256 on the
UTF-8 representation of the sorted list of ((page, number), 1, n-1, k) tuples.

| Reading | Lines | Interior m | SHA256 |
|---|---:|---:|---|
| ZL3b | 3580 | 225 | 2625dc8238224c4678e96c5664c7ecd0fed001babdb87bf663ee2cf963967d0c |
| IT2a | 3763 | 248 | ba1e7f304d05e6b4027b7c1034d6b18b727f7b884b17d7cdf47c12cde3eed98a |

## Gate

Test both gap marks, unreadable exclusion, removing both edges, exhaustive permutations, and a deliberate
error. Stop on any mismatch. Use Random(874), ZL then IT, drawing from pooled exact integer weights
under uniform exchange and a tilt by 2^X. Each reading must pass both arms.

| Arm | Exact call probability | Calls in 200 |
|---|---:|---:|
| Uniform | <=.05 | <=16 |
| Twice the odds | >=.80 | >=160 |

If a bound fails, report untestable and stop before either positional comparison. Commit all controls
before scoring.
