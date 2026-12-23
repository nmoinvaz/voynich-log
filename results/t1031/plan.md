# T1031 · Recount T912 under both position rules

[Issue #634](https://github.com/nmoinvaz/voynich-log/issues/634), based on f0393d27.
Use a new standard-library parser and estimator. I read the T912 driver and the T865 and
T859 input conventions for this review. No imports from those programs. T1017 previously
examined their separators. The gate is committed before manuscript counts.

## Index check

For a seven-word line require the code convention to give positions 0, 1/2 and 1.
The [written formula](../t912/plan.md#L8) instead gives 1/2, 1 and 3/2. Record the
inconsistency as a defect of the plan. A mutation moving the origin by one must fail.
Enumerate the assignments of a repeated word and a different-length singleton on this
interior. Check the exact permutation mean of Q for both origins with and without
holding lengths. Check the statistical generator against published PCG64 test vectors
before using any draws.

## Comparisons

Take numbered-folio P loci in ZL3b and IT2a, by page language, sorted by folio ID as
text and then file order. Resolve the first bracket choice. Split drawing markers and
commas, remove other tags and braces, retain lowercase a–z words. Use positions 3 through
n−2 on lines with n at least 7. Glyph lengths combine ch and sh only. K requires at least
40 interior instances. Compute B statistics exactly with rational arithmetic under both
origins. For each type, sum its centered positions, square, divide by its count and sum
over K, scaling by 12. In the expectation replace each square with the sum of the
permutation variance and the squared mean. The written origin needs a nonzero mean
term even in the plain null. Repeat within line by glyph length. Convert Q and each
expectation to d as filed. Do not score the IT2a-A manuscript.

To reproduce IT2a-A's two failed length checks, use the specified Random('912:label')
64-bit seeds, a standard-library implementation of the PCG64 float sequence, preserved
file order within lines, 10,000 draws per null from one stream, eight fixed calibration
copies and 16 bisections over [0,1] for the .07 target. Score 1,000 independently sorted
length plants. The plain call needs d >= .03 and upper p <= .0025. The template call
additionally requires those bars under the held null after centering its Q on the
plant's own held expectation. Compare the calls against the archived gate counts.
No other plant, bootstrap or natural-text control is part of this review.

| Deciding check | IT2a | ZL3b |
|---|---:|---:|
| B plain d | .0378 | .0410 |
| B length-held d | .0265 | .0287 |
| A length gradient, plain calls | 828 | — |
| A length gradient, both calls | 41 | — |

Supported for reproduction requires exact counts and agreement in d at three decimals
against the published output, using the endpoint convention in the code. Use absolute
error below .0005 against the reported four-place values to avoid double rounding.
Refuted with cases if any miss. Undecided if a check cannot run. The literal formula
is descriptive. T912 remains control-failed.
