# T1396 · Leaf and opening continuity

Base `0c88d19bd71d88aba9b17b91d31f98f5afb0b172`. Scope is #999,
results/t193_200.md:28–41 (T196 and T200), tasks.csv:198 (T197)
and findings.csv:200 (F199). The task and report numbers rotate.
Push before any count. Commit fixtures before manuscript scores.
Commit the blind pass before reading original code or dependencies.
Use a single reduced-priority process and only the standard library.

## Deciding comparisons

Each field in the report's T200 rows decides, including the two group
counts. Also compare each repeated value in F199 at its own precision
and the finding's call. Recount support means reproducing the published
undecided result, not finding an effect.

| Layout | Leaf n | Leaf JS | Opening n | Opening JS | Report p | F199 p |
|---|---:|---:|---:|---:|---:|---:|
| A | 51 | .812 | 37 | .838 | .117 | .12 |
| B | 35 | .803 | 23 | .809 | .855 | .86 |

The T196 page-turn pool precedes the orientation split. Check its
manuscript counts and observed means as nondeciding diagnostics.
Its Latin control and random cross-page comparison are separate tests
outside this recount.

| Layout | T196 page turns | Observed JS |
|---|---:|---:|
| A | 101 | .822 |
| B | 68 | .805 |

## Blind reconstruction

Read DATA/ivtff/ZL3b-n.txt in file order. Preserve panel suffixes and
record $L per page. Use numeric folios with r or v, paragraph P loci
and layouts A and B. Take first alternatives, keep text inside braces,
remove tags and split on dots, commas and drawing gaps. Reject tokens
outside lowercase letters. Count exact word spellings. Start paragraphs
at page changes, @ or <%> and after an explicit end. Keep order within
each page. Compare the last paragraph of a page to the first of its
successor in the same layout sequence. Require both to have at least
20 tokens. Provisionally test lengths after choosing the boundary
paragraphs so a short paragraph cannot promote an interior paragraph.

Assign a leaf to r then v of the same numeric folio and an opening to
v then r of the immediately following folio. Inspect suffixes but do
not invent a panel order. Log every candidate, page numbers, lengths,
orientation, eligibility and exclusions. Keep the parent pool distinct
from these two physical categories. Do not bridge a missing folio in
the strict opening count. Check whether the reviewed labels require
physical adjacency, orientation alone or a narrower panel pattern.

For each pair form unsmoothed relative word frequencies. Compute the
equal-weight Jensen–Shannon divergence in bits, H((P+Q)/2) minus half
the two entropies. Average divergences with equal weight per pair.
Within layout, compare the absolute difference of the two means to
label permutations preserving group sizes. Use the inclusive two-sided
tail with add-one correction. Blind seed 1396 reset per layout, 1000
draws per task row. After the blind commit, reconstruct the actual
draw count, seed, tail, ties, order, loader and grouping by code
review. Use the reviewed conventions and document every unstated step
and effect. Report both retained and deleted brace contents. Judge
under the logged loader if it alone reproduces the logged report.

## Tolerances and decision

* Counts and categories require equality. Deterministic JS values
  must agree when rounded to three decimals, half-unit .0005.
  Require the same last printed digit for any exact share.
* For each report p use .0005 + 4 hypot(SE_target, SE_own). For
  each finding p use .005 + 4 hypot(SE_target, SE_own). Compare
  unrounded recount p directly. Use actual target draws from source
  even if the ledger says otherwise. For an ordinary tail or sampled
  share use sqrt(p_own (1-p_own) / n_own). If no target SE is given,
  set SE_target = SE_own sqrt(n_own / n_target). For a simulated
  mean use draw SD / sqrt(n_own) and the same target scaling, plus
  half its final printed unit in the tolerance.
* If either share or p is zero, one or the 1/(n+1) floor, use
  pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2)
  and sqrt(pbar (1-pbar)/n) in each run. Use exact recorded target
  hits if available, else the nearest feasible count under its
  reported estimator and flag any ambiguity.
* Apply p < .01 to each unrounded permutation result. If neither
  layout clears it, reproduce F199 as undecided and do not rank
  page orders. A significant result warrants review of that layout.
  The recount is supported if every deciding value matches and the
  call follows, refuted on a deciding mismatch under the reviewed
  convention with a concrete case, undecided if a required check
  cannot run. The tolerance never moves the significance threshold.
  Compare reruns bytewise and require fixture success and mutation
  rejection.
