# T927 · Intervening records between opener pairs

[Issue 530](https://github.com/nmoinvaz/voynich-log/issues/530) at 45fce457.
File-order census on ZL3b and IT2a. No physical adjacency claim and no
rescoring. A sample unit is one ordered edge of two consecutive retained
paragraph lines within the same producer paragraph. Use the full T658
stream, including identical opener classes, and T707's four disjoint
positions in their original precedence. Each producer and reading decides
on all positions pooled. Report T707 positions separately.

## Gate

Identify a locus by source file row, keeping its locator, page and type.
Duplicate printed identifiers remain distinct. Ignore headers, comments
and inline markup. Recover retained P rows with their original text filters,
compare every row with lines_from in order and verify both full opener
streams and T707's ordered edges. Require T707 archived position counts and
their sum in T658. Ensure the same file positions make up both populations.
Do not examine the intervening records on real edges until the gate is
committed. Test comments, repeated IDs, a dropped P, a single interruption,
mixed types, an unbroken edge and a deliberate reversal. A failed check
is control-failed. A mapping that cannot identify a unique source location
is unresolved and gets no assumed zero.

## Count

For each edge, inspect the open interval of native records between its
endpoints. Any L, R, C or other non-P locus counts once toward interruption,
regardless of how many occur. Give a separate count for edges crossing
omitted P rows and for these P rows themselves. A P alone never counts
toward the 1% bar. Preserve pages, original types and all affected row
positions. Supported if all four complete cells have at most 1% interrupted
edges. Refuted if any complete cell exceeds it. Otherwise undecided.
