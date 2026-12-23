# T1099 · Independent review of the T669 ZL comparison

[Issue 702](https://github.com/nmoinvaz/voynich-log/issues/702) covers
only the [published ZL comparison](../t669/t669.md). T669 stays
undecided. No IT2a, H−U or secondary arm. The base is 27de4791.
The solver revision is 73d38a1c for provenance only. No solver is used.

| Class | Pairs | Mean cosine |
|---|---:|---:|
| S · same hand and section | 3839 | .1296 |
| H · same hand only | 2611 | .1320 |
| X · same section only | 2936 | .0655 |

| Gap | Observed | Null mean | Null p99 | Upper-tail p |
|---|---:|---:|---:|---:|
| S−H | −.0023 | −.0149 | −.0048 | .0021 |
| S−X | +.0642 | +.0636 | +.0649 | .148 |

Require exact counts, numeric differences within half the last
published unit, and the original mixed call. Supported on all
matches, refuted on any miss, undecided if blocked.

## Independence

Other runners produced T656 and T669. My earlier inventories T786,
T793, T794, T807 and T809 list T669. T786 marked it external-hand.
I saw the published report and plan. After filing I checked T669's
scoring and T656's delegated conventions. Record steps omitted by
the plans as defects. Reimplement the reader, weights, pair means
and null statistics in the standard library. Use NumPy only for
the original permutation stream. No reviewed imports.

## Gate

Commit synthetic tests before manuscript scoring. Require the three
pair classes and exclusion of a same-quire pair. With equal document
frequency, vectors (2,1) and (0,1) must have cosine 1/sqrt(5).
Enumerate all balanced permutations within two blocks of six pages
each. With a marker unique to each section, the original gap must
be 1 and exactly 2 of 400 assignments must reach it. Check the
random stream against the same space. A mutation allowing same-quire
pairs must fail.

## Recount

Read DATA/ivtff/ZL3b-n.txt and the released nmf_6_map.csv in
DATA/t457_topic/repo/nmf-notebooks/nmf_out. Retain mapped pages with
at least 50 readable words. Include all locus types. Use stable
word-count ranks for terciles and header order for ties. Weight raw
counts of words of two or more letters by smoothed inverse document
frequency using the retained pages. Keep terms on at least two and
at most 95% of pages. Normalize each vector to unit length.

Use only different-quire pairs. For S−H, exchange sections within
hand, language and tercile. For S−X, exchange hands within section,
language and tercile. Keep classes of at least 200 pairs. Use the
original 10,000 draws in batches of 500, first-seen block order,
seeds 656 and 657 respectively. Take the linearly interpolated 99th
percentile. Upper-tail p includes ties within 1e-12 and adds one
to numerator and denominator. The original code calls topic when
both p values are below .01, no topic effect when both exceed .05
and mixed otherwise. Report raw signs separately. Verify all CSVs
byte for byte.
