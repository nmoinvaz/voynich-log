# T1780 plan (issue #1386)

Does an interior merge that removes as many types as T1776's edge merge also raise the Voynich's
word link as much? Measure only. This version is committed before any thinned type count and any
link value of a thinned merge.

## Inputs and code

- T1776 at 5b7bff98 and T1779 at 63ef326b. `scripts/t1776_lib.py` and `scripts/t1779_lib.py` are
  imported unchanged: units, loaders, 11,000 tokens, `link`, the edge merge, the 3 classes and the
  link shuffle seed.
- IT2a-n.txt, sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 (deciding)
- ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc (not deciding)
- Solver built from origin/main, solver commit 73d38a1c. No script here calls it.

## Thinned interior merge

A word of 3 or more glyphs keeps its first and last glyph. Each interior glyph maps to a class
(gallows `k t p f cth ckh cph cfh`; `e ch sh`; other), and equal neighboring classes collapse.
It applies to some word types only. A type is merged in every place or in none.

## Choices the issue leaves open

1. **Which types.** The section's types in the first 11,000 tokens are sorted, then shuffled with
   `random.Random(seed)`, seeds 1780 to 1784. Types are taken in that order, so `s = k / types`.
2. **The size.** `k` is the smallest number of taken types at which the thinned merge removes as
   many types as T1776's edge merge removes from the same section. This matches the edge merge
   exactly instead of picking a point in 60 to 65%. The share must still fall in 60 to 65%.
3. Short words are types too. Taking one changes nothing.
4. As in T1779, classes are written `G E O`, which no glyph uses. So a merged word never equals an
   unmerged one, and s must be near 1.
5. The link shuffle seed stays 1776 for every value, as T1776 did. "Spread" is the highest minus
   the lowest interior G over the 5 pick seeds.
6. ZL3b takes the same rule, matched to its own edge merge. It is reported as unreachable if the
   full interior merge removes too few.

## Known overlap

The two merges are not disjoint. T1776's merge includes the twin step, which maps `sh` to `ch` and
collapses doubled glyphs inside words. The 3 classes with collapse do much the same. A **refuted**
result would not separate "any merge this large" from "the shared twin step". The unthinned pair
below does not remove this overlap on the interior side.

## Order

`scripts/t1780_run.sh count` counts types only and finds each s. Its result is added below and
committed before any link value. Then `gate`, committed, then `score`.

## Gate and power forecast

| Item | Bar |
|---|---|
| An s exists | every pick seed, IT2a A and B |
| T1776's edge G reproduces | within .02 of 1.926 (A) and 1.641 (B) |
| Interior G spread over the 5 pick seeds | below .3 in A and in B |

Any item short: **control-failed**, and the manuscript is not scored.

The gate computes each interior G but writes only the spread. The issue plants no positive control.
The edge G reproduction is the control on the code.

## Decision

| Verdict | Rule, in every pick seed, IT2a A and B |
|---|---|
| supported (the edges are special) | interior G below 1.3, and at least .3 below the edge G |
| refuted | interior G at least the edge G minus .1 |
| undecided | anything else |

The edge G here is the section's edge G at link seed 1776. Abstain: **undecided** if a G is
undefined, if two runs differ, or if an input hash differs from those above.

## Not deciding

- A pair without thinning, on IT2a and ZL3b: drop the first glyph only (edge), and the 3 classes
  alone, with no collapse (interior). G for each.
- ZL3b under the edge merge and the thinned interior merge.

## Runs

Python 3.14 standard library, one process at `nice -n 10`. Each `t1780_run.sh` step runs twice,
with `PYTHONHASHSEED` 0 and 1, and compares the outputs byte for byte. Sets are sorted before any
seeded shuffle.

## Result of the count

An s exists for every pick seed in IT2a A and B (`count.md`). s is 0.944 to 0.947 in A and 0.899 to
0.909 in B. Removal matches the edge merge: 63.17% in A, 60.05% in B. In ZL3b B the edge merge
removes 59.04%, under the range; the thinned merge is matched to it all the same (not deciding).
No link value of a thinned merge had been computed.
