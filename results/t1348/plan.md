# T1348 · Independent GC2a recount

Base `ae88a08e8e10f54f71133841e25766f669e106e8`. The permitted records
are #951, T646 plan, README, table, tasks.csv:647 and findings.csv:791.
Freeze and push this file before counting. Commit toy checks before
scoring. Preserve and commit the blind pass before reading implementations
or other output. Review under the original conventions and log missing
steps and effects. Use only standard library Python, nice 10, at most two
processes. No inference about meaning. Controls, 4a, 11a, moved and
exploratory rows are excluded. Use the published ZL and control
comparators as fixed inputs where required by a bar.

## Parse and blind limits

Read DATA/ivtff/GC2a-n.txt in file order, keeping panel IDs. Use page
metadata, Currier A and B separately unless pooled. Preserve numbered
loci and paragraph or label type. Mark new pages, @ and <%> starts and
<$> ends. Resolve primary alternatives, keep ligature contents, remove
tags, split on dots and commas. Flag drawing gaps by matching numbered
loci in ZL3b-n and IT2a-n. Do not infer their position. Exclude flagged
lines for the width series. Preserve invalid flags before dropping
unreadable tokens. Allow a later readable token to become first.
For EVA glyphs use compound gallows, ch and sh before single letters.
Use adjacent retained words within line and adjacent retained lines
within paragraph unless the item specifies another population.

The permitted texts give only examples of the pooled v101 conversion.
Do not guess a complete alphabet or fit one to the scores. Blind work
will preserve raw locus inventories and counts for identifiable GC
features, plus a separate reclassification of printed values against
their bars. Mark unidentifiable raw statistics, thresholds, reference
distributions and null algorithms unresolved until review. A blind
table reclassification alone cannot support the recount. After commit
recover the adapter and the exact populations and algorithms, using
independent implementations including prior independent recount tools
where applicable. Verify every GC manuscript statistic from the inputs.
Use the reviewed seed, draw count, comparison precision and tie rules.
Keep fixed comparator and control inputs distinct from measured GC data.

## Statistics and bars

Use unrounded values. Require both layouts for split rows. Pooled rows
get one call. For exact legacy definitions identified only by script
name the references below follow T646 plan lines 70–113.

| Row | Statistic and pass rule |
|---|---|
| 1a | T219 both-end removal link minus first-only removal link at least .30 |
| 1b | T225 best cut removes at least one glyph per end |
| 1c | T395 slot dependence D at least .05 |
| 1d | T412b e and i run R below the natural minimum, no spelled call |
| 1e | T412c pooled bench gallows z at least 3 and transfer ratio at least .5 |
| 1f | T412d context-set classification in all ten switches (context z at least 4) |
| 1g | T412d free classification for all four run switches |
| 1h | T419b body R and Q3 yield partly set and shared classes |
| 1i | T419d M1 body-closer length delta and z give budget |
| 2a | T327 adjacent last-first MI z at least 4 above all 200 nulls |
| 2b | T327 same-glyph O/E with z at most −4 below every null |
| 3a | T335 first z at least 3 and above remainder z |
| 3b | T384 common-word rho lower bound above every exempt surrogate |
| 4b | T332 hidden junction pooled z below 3 |
| 4c | T327 same opening O/E and z at most −4 below all nulls |
| 4d | T330 pooled conditional word avoidance z below 2 |
| 4e | T404 split excess and pooled z below 2 |
| 4f | T407 pooled continuation D interval spans zero |
| 5a | T326 combined opening effect z below 3 |
| 6a | T358 opening echo peak at least .05, z at least 4, maximum control below half |
| 6b | T386 copied runs K interval below midpoint |
| 7a | T367 adjacent end-start, end-end and start-start excess MI ratios all word-like |
| 7b | T369 neighboring ending R and classification. Neither layout agreement-like to pass. Apply issue significance separately |
| 7c | T391 vowel profile closer to letter centroid than alternative |
| 8a | T375 line-final m excess at least .02 at z at least 5 |
| 8b | T377 paragraph-final m excess at least .02 at z at least 5 and vector correlation z at least 3 |
| 8c | T194 line fullness contrast fails to reach +5% at p below .01 |
| 9a | T383 plume and next word z at least 5 |
| 9b | T383 nearby plume z at least 5 |
| 9c | T383 nearby loop z at least 5 |
| 9d | T383 first-line plume z at least 5 and O/E above 1 |
| 9e | T383 crowd effect does not reach z at least 5 with O/E above 1 |
| 10a | T402 lower end lock exceeds reference maximum |
| 10b | T403 swap rates at or below reference maximum |
| 10c | T409 label closer rate in matched 99% interval |
| 11b | T434b last-word fit F lower bound above M |
| 11c | T434k width elasticity upper bound below calibrated bar |
| 11d | T434g split E upper bound below E_03 |
| 11e | T434l singleton paragraph endings fraction and count, upper bound below calibrated bar |
| 11f | T434i page closure D upper bound below E1/4 |
| L1 | T611 top ten share of line-opening y excess under 50% |
| L5 | T630 lag-two O/E at or below chain 95th percentile |

## Error and decision

Exact integers and categories require equality. For deterministic printed
statistics allow half a last printed unit (percentage points for percent).
For each simulation-based value add 4 hypot(SE_T646, SE_own) before
rounding, retaining both components. Use each run's own N and estimates.
For mean use SD/sqrt(N), for tail p use sqrt(p(1-p)/N) with each tail
floored at 1/(N+1). For z use SD of −u−z(u²−1)/2 divided by sqrt(N),
where u is a standardized null draw. Propagate through ratios including
paired covariance via per-draw linearization. For quantiles use 2000
empirical resamples of the draw distribution at the same size or the
equivalent order-statistic simulation (seed 1348). Use independent
moments for original missing moments at the original draw count. If
draws are unavailable use full independent reruns at 20 consecutive
seeds starting at 1348 to estimate single-run SD, or analytic normal
approximations for a null z (sqrt((1+z²/2)/N)) or percentile from
its reported spread and normal density. Record the method. Never
use a simulation tolerance to move a decision threshold.

Each of the 42 issue-rule calls and their tally (testable, replicate,
weaker, contradict, residual, share and verdict) decides. Compare against
the original row calls with the explicit F790 qualification to 7b.
Keep the same-side misses separate from an opposite class without
p < .05. The latter stays testable and unresolved. F790's listed
counts leave exactly this case. Also report the README's convention
of folding it into weaker and the stricter table's opposite-class call.
For the issue require opposite evidence at p < .05 (one-sided z at
least 1.645 or an interval wholly opposite). Any contradiction puts
structure in doubt. Otherwise at least 80% replication supports it,
else partial. Compare GC values and strict calls as diagnostics.
Supported if all deciding rows match, refuted on a deciding mismatch
with a concrete case, undecided if a required row cannot run. No
substitution of a stored score for a missing measurement. Write
checks.csv per value, report any failures and text discrepancies.
Require --verify exit 0 and --mutate exit 1. Compare reruns bytewise.
