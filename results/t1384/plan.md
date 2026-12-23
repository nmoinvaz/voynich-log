# T1384 · Quire distances in binding order

Base `4a6978b5491d28f8187e683bbd8e665326a5d9ce`. Before counting,
read only #987, results/t269.md, t269_A.md, t269_B.md, results/t268.md,
tasks.csv:269–270 and findings.csv:271–272. Push this plan first. Commit
toy fixtures before scoring and the blind inventory before opening any
original implementation or log. No control recomputation or inference
about meaning. Use the standard library, serially at niceness 10.

## Frozen comparisons

Each manuscript value in the combined and layout-specific T269 reports
decides, including repeated summaries and the quire header counts. The
F271 restatements and decision also decide. Use the reviewed convention
for missing definitions. Quire keys must agree, independent of tie order.

| Layout | Pages by header Q |
|---|---|
| A | A 16, C 16, B 14, D 12, G 12, O 12, S 10, E 8, F 8, Q 4, H 2 |
| B | T 23, M 20, F 8, E 8, Q 6, N 6, D 4, G 4, H 3 |

| Layout | k | Same | Cross | Cross block pairs | Cross minus same if printed |
|---|---:|---:|---:|---:|---:|
| A | 1 | 1.45 | 1.95 | 148 | +0.50 |
| A | 2 | 1.53 | 1.98 | 293 | +0.45 |
| A | 4 | 1.60 | 1.78 | 442 | |
| A | 8 | 1.59 | 1.61 | 679 | |
| B | 1 | 1.39 | 1.62 | 258 | +0.22 |
| B | 2 | 1.49 | 1.60 | 546 | +0.11 |
| B | 4 | 1.52 | 1.71 | 1122 | |
| B | 8 | 1.52 | 1.80 | 1813 | |

| Layout | G | Lower | Upper | Fixed control | Call |
|---|---:|---:|---:|---|---|
| A | +0.14 | +0.04 | +0.24 | fail | no verdict (control failed) |
| B | +0.13 | +0.06 | +0.19 | pass | smooth |

F271 calls B smooth with an additional positive step at the break,
supported. Check that both reported B contrasts reach .10. Treat
T268's overlapping same and cross values and adjacent pair counts
(A 1002 and 148, B 7656 and 258) as diagnostics only. The parent
study's far, random, section and longer-lag tests are outside scope.

## Parse, order and weighting

Read DATA/ivtff/ZL3b-n.txt, panel by panel in transcription order,
retaining the page id and header $L and $Q. Keep A and B separate.
Use numeric folio and side with panel suffix to check binding order.
Count only paragraph P loci. Resolve the first reading in alternatives,
retain letters in braces, split at dots, commas and drawing gaps, strip
other tags and drop tokens outside lowercase letters. Preserve compound
gallows and ch/sh as units. Remove the whole paragraph-first line
(marked @ or <%>, provisionally also first on page or after an end).
Concatenate remaining words on each page, split into nonoverlapping
complete blocks of 24 starting at the first retained word and discard
tails. Initially keep all pages with retained words in their layout's
distance index, including those without a complete block.

At k = 1, 2, 4, 8 take pages i and i+k in the layout. Same means
equal header Q, cross means unequal Q. Take the Cartesian product of
blocks, count each pair once, and average R over block pairs, so a
page pair contributes its block-count product. Compute G as same(8)
minus same(1). Compute cross minus same at each lag before rounding.

The permitted reports name R without specifying its features,
normalization or formula. They do not identify the bootstrap weights,
seed or interval indices either. Preserve page streams by counts and
digests, block and pair inventories and header counts blind. Mark R,
distances, contrasts, G, endpoints and calls unresolved in that pass.
Do not infer a distance by matching target means. After committing the
blind pass, read the original definitions, implement them independently
and record each unstated step and effect in unstated.csv. Use the
original stream, ordering, eligibility, R and resampling conventions.
Run both brace treatments with the other choices fixed. If only the
logged-era loader reproduces the target, judge that reading and show
the committed loader beside it. Keep the blind pass unchanged.

## Uncertainty and decision

Counts and labels must match exactly. For deterministic distances and
contrasts require equality to the last printed digit (two decimals,
half-unit .005 and the original rounding rule at ties). Bootstrap both
endpoints of G with 300 page resamples, retaining the paired lag
structure. Provisionally use page multiplicities at the two ends
and the central 95% empirical interval. Resolve any ambiguity by the
reviewed implementation. Keep the bootstrap draws and the bound indices.

For each bound estimate own Monte Carlo SE by the SD of that empirical
order statistic over 10000 resamples of the 300 draws with replacement
(seed 1384, or equivalent beta order-statistic sampling). Use the
reviewed quantile convention. Target SE if absent equals own SE times
sqrt(own draws / target draws). Tolerance for each endpoint is
.005 + 4 sqrt(SE_target² + SE_own²). Do not use the tolerance to move
the decision boundary. No other simulated value is reported for the
manuscript. If needed, for a shuffled mean use SD/sqrt(n), for z use
sqrt((1+z²/2)/n), and for a p or share use sqrt(p(1-p)/n). If either
hits 0, 1 or 1/(n+1), use the pooled p = (target hits + own hits + 1) /
(target draws + own draws + 2) in both SEs. Add four SEs of the
difference to half the final displayed digit in each such case.

Take the printed control outcomes as fixed, including the A failure
despite the rounded SLOW G of +.10. Make no A inference. B is smooth
if G >= .10 and its interval excludes zero, steps if |G| < .05 and
cross minus same >= .10 at k = 1 or 2, otherwise undecided. A positive
cross contrast can coexist with the smooth call. The recount is
supported if every deciding value and call matches, refuted on a
deciding mismatch under the reviewed convention with a concrete case,
undecided if a required check cannot run. Save one comparison per
value with source line, verify all fixtures and reject mutations.
Require byte-identical reruns.
