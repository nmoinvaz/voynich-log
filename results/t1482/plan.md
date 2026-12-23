# T1482 · Nesting distance and sheet order

Freeze at fc6b2a20543424fcebce838ae839134b21c55af5. I wrote neither
T299 nor T300. Before counting use only #1085, results/t300.md,
tasks.csv:300–301 and findings.csv:303. Push this plan and commit
toy checks before scoring. Commit blind results before reading the
original code and dependencies. This is a physical layout audit.

## Deciding targets

Require exactly 11 strata, 45 leaf pairs and 174 page pairs across
the fold. Check each stratum key and each distance with multiplicity.

| Quire, language, sum | Sheet distances |
|---|---|
| AA5 | [1, 1, 3, 3] |
| BA5 | [1, 1, 3] |
| CA5 | [1, 1, 3, 3] |
| MB5 | [1, 1, 3, 3] |
| MB6 | [2, 2, 4, 4] |
| MB7 | [1, 1, 3, 3] |
| TB5 | [1, 1, 3, 3] |
| TB6 | [2, 2, 4, 4] |
| TB7 | [1, 1, 3, 3, 5, 5] |
| TB8 | [2, 2, 4, 4] |
| TB9 | [1, 1, 3, 3] |

Each slope and both permutation tails in results/t300.md:7–32
decide. Scale d2 by 1000. Use five seeds per tasks.csv:301.
Check the report's “3 seeds pooled” label separately as a text
diagnostic. Test both pool sizes if the label and the code disagree.

| Text | Writing order | Slope of d2 x 1000 per sheet of nesting distance | p (nest effect) | p (reverse) |
|---|---|---:|---:|---:|
| Voynich | unknown | +1.689 | 0.1023 | 0.8978 |
| Voynich A only | unknown | +2.919 | 0.3205 | 0.6893 |
| Voynich B only | unknown | +1.391 | 0.1101 | 0.8900 |
| Voynich quire A | unknown | +8.130 | 0.5086 | 0.6568 |
| Voynich quire B | unknown | -10.448 | 1.0000 | 0.3369 |
| Voynich quire C | unknown | +6.620 | 0.1655 | 1.0000 |
| Voynich quire M | unknown | -0.739 | 0.8062 | 0.1983 |
| Voynich quire T | unknown | +2.190 | 0.0776 | 0.9225 |
| Scribe seed 21 | nesting order | +12.035 | 0.0001 | 1.0000 |
| Scribe seed 21 | binding order | +1.715 | 0.2330 | 0.7671 |
| Scribe seed 21 | sheets as units, shuffled | -1.479 | 0.7153 | 0.2848 |
| Scribe seed 22 | nesting order | +6.732 | 0.0025 | 0.9976 |
| Scribe seed 22 | binding order | -0.074 | 0.5181 | 0.4820 |
| Scribe seed 22 | sheets as units, shuffled | -2.999 | 0.8698 | 0.1303 |
| Scribe seed 23 | nesting order | +9.533 | 0.0004 | 0.9997 |
| Scribe seed 23 | binding order | -2.746 | 0.9624 | 0.0377 |
| Scribe seed 23 | sheets as units, shuffled | -5.953 | 0.9865 | 0.0136 |
| Scribe seed 24 | nesting order | +12.311 | 0.0001 | 1.0000 |
| Scribe seed 24 | binding order | -0.164 | 0.5470 | 0.4531 |
| Scribe seed 24 | sheets as units, shuffled | +3.258 | 0.1496 | 0.8505 |
| Scribe seed 25 | nesting order | +6.465 | 0.0007 | 0.9994 |
| Scribe seed 25 | binding order | +3.555 | 0.0614 | 0.9387 |
| Scribe seed 25 | sheets as units, shuffled | +2.053 | 0.1630 | 0.8371 |
| Scribe, 3 seeds pooled | nesting order | +9.415 | 0.0001 | 1.0000 |
| Scribe, 3 seeds pooled | binding order | +0.457 | 0.3111 | 0.6890 |
| Scribe, 3 seeds pooled | sheets as units, shuffled | -1.024 | 0.8085 | 0.1916 |

Check the controls at line 34. Require at least four of five nesting
seeds at p < .05, and pooled two-sided p ≥ .05 for binding and
shuffled sheets separately. Check line 35's +1.689 and .1023.
With passing controls, p < .05 favors nesting, reverse p < .05
reverses it, otherwise unsupported. Preserve exploratory status because
the measure was chosen after T299. Check F302's numerical repeats
and the below-all and inside-binding comparisons. Test reported
control inequalities on the actual values at their printed precision
and distinguish these from the formal gates. The physical inference
and claims about T301 do not decide this numerical audit.

| F302 | Values |
|---|---|
| Manuscript | +1.69, .10, A +2.92, B +1.39, +1.689 and .1023 |
| Nesting | +6.5 to +12.3, p ≤ .0025 in 5/5, +12.0, +6.7, +9.5, +12.3, +6.5 |
| Binding | −2.7 to +3.6, pooled +.46 |
| Shuffled | −6.0 to +3.3, pooled −1.02 |

## Nondeciding seriation

Check all ranks and smoothest paths below exactly up to path reversal.
Require five sheets and 60 paths. F302 repeats 4/60, 32, 23 and
true-order ranks spanning 1–5.

| Text | Nesting order 1-2-3-4-5 | Layfield-Davis table 14 | Layfield-Davis table 15 | Smoothest path (sheets) |
|---|---:|---:|---:|---|
| Voynich | 23 | 32 | 4 | 3-2-1-4-5 |
| Scribe seed 21, nesting order written | 1 | 40 | 56 | 1-2-3-4-5 |
| Scribe seed 22, nesting order written | 5 | 8 | 30 | 4-3-2-1-5 |
| Scribe seed 23, nesting order written | 1 | 50 | 45 | 1-2-3-4-5 |
| Scribe seed 24, nesting order written | 2 | 41 | 54 | 1-2-3-5-4 |
| Scribe seed 25, nesting order written | 2 | 29 | 44 | 3-2-1-4-5 |

## Blind reconstruction

* Start with DATA/ivtff/ZL3b-n.txt, numbered A/B panels, nonempty
  paragraph lines, first bracket choices, retained brace contents,
  lowercase words, dots, commas and drawing breaks as separators.
  Use whole transliterated word types. Pool panels by folio side.
  Use the first header's Q, F and B for quire, position and sheet.
  Decode position codes only as layout indices. Pair first-half and
  second-half leaves of different sheets in the same quire and
  language. Retain sides of at least 30 words. Group by quire,
  language and sum of sheet numbers, retaining varying distances.
* D is not defined in the permitted records. Provisionally use
  squared word-frequency distance divided by (1/n1 + 1/n2).
  Subtract one, multiply by (1/n1 + 1/n2), average page comparisons
  per leaf pair and multiply by 1000. Fit a common slope after
  centering within strata. Shuffle distances within strata 10000
  times per test, both tails inclusive with plus-one correction.
  Use seed 1482. Use twice the smaller tail capped at one.
* The T287 stream recipe is unspecified. Provisionally draw words
  from layout frequencies, copying from a short recent window with
  probability one half. Fill manuscript capacities in binding,
  nesting and permuted whole-sheet order per quire with seeds
  21–25. Initially average pair distances over seeds for pooling.
  Report controls before interpreting manuscript estimates.
* For M, average cross-sheet page distances and rank edge sums of
  all undirected paths. Preserve the full blind ranking. The two
  named external paths are not specified in the permitted records.
  Defer their identification to source review. Keep every blind
  departure visible. Review actual parsing, D, order, streams,
  draws, pooling, tails and paths after the blind commit.

## Precision and verdict

Counts, keys, distances in sheets, seed IDs, ranks, path identities
and calls exact. Deterministic slopes round to the last printed
digit. Half units are .0005, .005 and .05 at three, two and one
decimal places. For p use .00005 at four places or .005 at two.
Add four times hypot(SE_target, SE_own) to the half unit for each
draw-based quantity, using actual code draw counts.

For a permutation rate use sqrt(p(1−p)/n) in each run. If either
rate is zero, one or 1/(n+1), use the common rate (target hits +
own hits + 1)/(target draws + own draws + 2) for the two SEs.
Use exact tail counts when available, else nearest counts from
the most precise printed p with the actual correction inverted.
For a single simulated slope, one independent stream is one draw.
Use the between-seed sample SD per writing order across the five
seeds as the one-draw SE. Divide by sqrt(number of seeds) for a
pooled slope. For range endpoints use the corresponding single
seed tolerance. Also report exact rounded seed matches. The
permutation draw count does not measure uncertainty in a simulated
slope. Use the most precise rate for repeated comparisons.

If order matters, run hash seeds 0 through 4, report the range and
judge distance to that range under the same tolerances. Report any
unstable gates. If the historical loader alone fits, judge under
it and show committed-loader results alongside. Supported if every
deciding check passes and controls and exploratory call follow,
refuted on a deciding failure with a concrete example, undecided
if a required check cannot run. Use the standard library, at most
two processes, niceness 10. Require verification exit zero,
mutation exit one and byte-identical reruns.
