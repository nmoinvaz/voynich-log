# T1112 · Independent recount of F914

Freeze before any score. Only ZL3b B, the required left check and primary W.
T825 stays refuted. No side statistics, other readings, variants or original gate.
Use DATA/ivtff/ZL3b-n.txt and Python's standard library. No solver (last solver
commit 73d38a1c). No import or execution of reviewed code.

T825 and its parent T823 were another runner's work. I saw the published plan and
result. My T883 inventory recorded both as outside. My T1017 listed dependencies
T806 and T817. I worked on T667 length and T793 drawing gaps. I inspected the
reader, residuals and draw conventions in T825, T806 and T817 before this gate
to resolve details missing from the plan. I reuse the generic PCG64 arithmetic
and test vectors I used for T1031. Everything specific to this recount is new.

## Conventions

Keep all nonempty B paragraph loci in file order. Use explicit starts and ends,
including after skipping other loci. Remove comments before flags. Keep empty
alternatives as unreadable slots. Strip braces, apostrophes and tags. Use the
first alternative, split on periods, commas, whitespace and both drawing marks.
Compound benches, ch, sh and numbered escapes each count once. Count a space
between words. Words with ? occupy width only. Subtract page means and then
pooled position offsets from readable lengths. First overrides last. Use the
mean square over readable interior words.

Exclude exchanges across page or paragraph breaks for real neighbors. Require
both lines free of drawing gaps and at least one other gap-free P line on the
page. Use readable interiors with starting columns at distance <=2 and >=10
respectively, requiring both groups. Average inside each group per lower word.
Test the preceding readable slot (including first, never skipping a slot) on
the real qualifying words against within-page and position exchanges.
Only if left >= .06 and p <= .05, compare the real mean product difference
with stand-ins pooled over the words qualifying anew per draw. Require W < .025
and p > .05. Scale each excess by the interior mean square.

Use 999 draws per check. Seed PCG64 from Random("825 neighbor ZL B") or
Random("825 exchange ZL B") via getrandbits(64). Assign readable residuals
in encounter order to slots sorted by uniform within cell. Draw one stand-in
per lower line in encounter order with replacement excluding self and true
upper. Use upper tails with 1e-12 tie allowance and add one to each count and
denominator. Report unstated steps as plan defects.

## Acceptance

| Check | Target | Absolute tolerance |
|---|---:|---:|
| Lower words | 10237 | 0 |
| Left | .124 | .0005 |
| Left p | .001 | .0005 |
| W | -.005 | .0005 |
| W p | .68 | .005 |

Supported only on all matches and decisions, refuted on a miss, undecided if
a check cannot run. Before scoring, commit exact toy checks for parsing, gaps,
breaks, residuals, boundary distances, both positive signals and generator
vectors. A mutation dropping the inclusive near boundary must fail.
