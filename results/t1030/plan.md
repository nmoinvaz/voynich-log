# T1030 · Independent recount of the v101 shape comparison

[Issue #633](https://github.com/nmoinvaz/voynich-log/issues/633), branch from fa2a8481.
Use Python's standard library, GC2a-n.txt and the GC mapping in T442b. Write a new parser
and estimator. T1017 inspected T930's loader and the corresponding T788 separator code.
This review has prior knowledge of those conventions and the published totals. It imports
neither implementation. The specifications are the [T930 plan](../t930/plan.md),
[report](../t930/README.md) and inherited [T788 units](../t788/plan.md).

## Checks before manuscript counts

Make two pages in alternating quires. Each has six paragraph lines and a single mixed
stratum of two distinct spellings with three occurrences each. In both halves one word
takes the minority form on every occurrence. Enumerate every allocation of three marks
within each half. For the first word check the exact mean 3/2 and variance 9/20, and the
full product statistic over the Cartesian product. Require S = 10 on aligned labels,
S = -10 after exchanging the two spellings' marks in the second half, mean 0 and
variance 4 over the 400 allocations. Also test a one-type stratum, line deduplication,
three-token cutoff and punctuation. Mutation omits the finite-population correction
and must fail. Commit the passing gate before reading real counts.

## Unit choices

Use paragraph loci with page quire tags, alternating the documented sequence
A B C D E F G H I J K L M N O Q S T. Split on dots, commas, whitespace and drawing
breaks, delete comments, paragraph tags, apostrophes and braces, choose the first
bracket branch and keep high codes as units. Reject words with an unmapped unit.
Use first, middle or last position before rejection and the literal paragraph-start
mark. Count the last occurrence per spelling, locus and pair of adjacent EVA characters
within each family. Strata additionally distinguish page, position and paragraph start.
Keep strata with at least two spellings. Include types having at least three positions
per half in those strata. Count coverage over both halves. Give a zero contribution
where either half has zero variance.

Within each stratum of size N with K minority marks and n occurrences of a given word,
sum nK/N and n(K/N)(1-K/N)(N-n)/(N-1) separately over strata for each half.
Multiply the two standardized residuals and sum across types. Pool the three rare
families by addition. The separate simulation uses Random(1030), 10,000 independent
allocations of each stratum's minority total to uniformly selected slots, and
(1 + draws at or above S) / 10,001. This p is descriptive.

| Family | Main | Other | Mixed positions | Types | Covered |
|---|---|---|---:|---:|---:|
| sh | 2 | 3 5 % + ! | 2499 | 37 | 1694 |
| o | o | A | 13948 | 223 | 9614 |
| y | 9 | ( | 12379 | 234 | 8917 |
| r | y | x Y | 4051 | 65 | 2915 |

Supported requires all three counts exactly in every family plus S rounding to
-5.4 for sh and 13.3 for pooled rare. Refuted if any fails, with cases.
Undecided if a check cannot run. Record discrepancies and any interpretation
of unstated steps explicitly. Do not tune the calculations to the targets.
