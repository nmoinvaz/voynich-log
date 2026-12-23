# T1503 · Recount of T604 label one-offs

Base 7ab8f3a02bb58c0785a8ecd45724b54417d5b4e7. I wrote neither
T599 nor T604. Until this plan use only #1106, results/t599/,
results/t604/, tasks.csv:600,605 and findings.csv:685. Push the plan
before counts. Commit toy checks before scores. Commit blind counts
before opening original programs or dependencies. Measure only.

## Inputs and blind choices

* Use DATA/ivtff/ZL3b-n.txt. Track page section I. Use P loci for
  running text and L loci for labels. Start with first alternatives,
  retain brace contents, remove other tags, join commas and split
  drawing gaps and dots. Require lowercase letters. Drop individual
  unreadable running words and whole unreadable label loci. Group
  cth, ckh, cph, cfh, ch and sh as individual glyphs.
* Count types once per set if frequency is one. Sample token indices
  without replacement in file order with seed 605. Use the full pool
  for labels and remove each sampled token from its own reference.
  Compare length, summed marginal first and last total variation,
  conditional entropy in bits over concatenated glyph tuples with
  a boundary after each word, share found and share having another
  type at exactly one insertion, deletion or substitution.
* Pool marginal glyph references over full null singleton sets.
  Use the smallest singleton size across draws for TV and entropy.
  Cut each null once with seed 6050. Average 30 cuts per other set,
  preserving order within cuts. Use the control stream for its cuts
  provisionally. Use inclusive tails with one added to numerator and
  denominator, upper only for TV and twice the smaller tail capped
  at one for other measures. Freeze all source-dependent differences
  in the review table. Use the actual draw counts after source review.
* V1 calibration draws with seed 6041. V1 plant with seed 6040,
  distinct token proposals excluding repeated label types, accepting
  with probability (1−963/N)^(c−1). Withhold each accepted token.
  V2 calibration seed 6141. V2 plant seed 6140, independent type
  inclusion at c(964/N)(1−963/(N−1))^(c−1) excluding retained types.
  For power shuffle each singleton internally with seed 6042 or
  remove the last glyph. Check the registered gates before any
  exploratory scoring. No registered label score on failure.
* Check v2 and the section-matched sensitivity descriptively,
  including section P. Check the diagnosis in the addendum where
  defined. No recount of T599's separate join hypothesis.

## Frozen headline values

| Quantity | Target |
|---|---|
| Running words, label tokens, label singletons | 32280, 964, 623 |
| Label and running singletons per token in task context | 64.6%, 48.0% |
| Null draws, seed, median, approximate mean, cut | 1000, 605, 462, about 463, 393 |
| V1 calibration by measure in plan order | 8, 6, 7, 19, 5 of 200 |
| V1 planted differences at .05 | 2 of 5, length .018 and found .006 |
| V1 result | control-failed |
| V2 calibration by measure | 54, 36, 23, 71, 41 of 1000 |
| V2 plant | 442, zero differences |
| V2 result | 4 of 5 at .01, refuted descriptively |
| V2 length, TV, h2 | 5.83 vs 5.41, .519 vs .125, 2.549 vs 2.490 with p .028 |
| V2 first o, found, neighbors | 51.8 vs 20.6%, 37.6 vs 63.4%, 80.3 vs 91.5% |
| V2 calibration range and power | 2.3–7.1%, both manipulations all five p ≤ .002 |
| Diagnosis, distinct plant at 462 versus natural | .612 vs .634 |
| Diagnosis, seed 8000 calibration | 6.5% of 2000 |
| Section exclusions Z and A | 326 and 139 tokens |

## Deciding rows and precision

The corpus counts, singleton counts, pooled null, v1 calibration and
plant, and registered call decide. Power is a diagnostic. V2 label
scores, controls, secondary breakdowns and diagnosis are checked
but do not decide. Every calibration measure must have 2–8% of
checks at p < .05 inclusive of the window edges. The plant must
have at most one of five p < .05. Otherwise control-failed. If both
pass, zero measures at p < .01 favors the hypothesis, at least two
refute it and one leaves it undecided.

Counts without draws, seed IDs, fixed sizes and deterministic calls
are exact. Require deterministic label values to round to the last
digit. Half units are .5 for integers, .005 for two decimals,
.0005 for three decimals or one decimal percent. For full precision
use half a unit in the final recorded place. Compare as stored
numbers and report rounding matches separately.

For each draw-based measure add 4 hypot(SE_target, SE_own) to the
half unit. Where unreported use SE_target = SE_own times
sqrt(own draws / target draws). For means use sample SD over sqrt(n).
For quantiles use half the empirical spacing at q ± sqrt(q(1−q)/n),
clipped to the unit interval. Compare the fixed-seed cut size exactly.
For independent cuts use their mean SE. For an unreplicated planted
or power sample use the same-statistic null SD for one draw plus
any cut SE in quadrature. For independent plant size use the square
root of the sum of inclusion variances. For calibration counts
scale the share SE by the number of checks. For a tail or share use
sqrt(p(1−p)/n). If either share is zero, one or the floor 1/(n+1),
use (target hits + own hits + 1)/(target draws + own draws + 2)
for both SEs. Invert plus-one tails first and propagate the factor
of two for two-sided p. Compare gates under these same allowances
if sampling changes a crossing and report raw outcomes. Judge a
resolved failure beyond tolerance as a failure.

If order matters, run hash seeds 0 through 4, report ranges and
judge distance to the range. If the historical loader alone recovers
the results, judge under it and show committed values alongside.
Supported if all deciding values and outcomes follow, refuted on a
deciding failure with a concrete case, undecided if a required check
cannot run. Require verification exit zero, mutation exit one and
byte-identical reruns. Standard library, niceness 10, at most two
processes.

## Exact targets

Paths use zero-based indices. The empty v2 plant difference list
has length zero. Each row below is one scalar from the four records.

| Record | Field | Target |
|---|---|---|
| controls_v1 | calibration.length.hits | 8 |
| controls_v1 | calibration.length.of | 200 |
| controls_v1 | calibration.length.passed | true |
| controls_v1 | calibration.edge_tv.hits | 6 |
| controls_v1 | calibration.edge_tv.of | 200 |
| controls_v1 | calibration.edge_tv.passed | true |
| controls_v1 | calibration.h2.hits | 7 |
| controls_v1 | calibration.h2.of | 200 |
| controls_v1 | calibration.h2.passed | true |
| controls_v1 | calibration.found.hits | 19 |
| controls_v1 | calibration.found.of | 200 |
| controls_v1 | calibration.neighbors.hits | 5 |
| controls_v1 | calibration.neighbors.of | 200 |
| controls_v1 | calibration.neighbors.passed | true |
| controls_v1 | planted.measures.length.value | 5.61637239165329 |
| controls_v1 | planted.measures.length.median | 5.410929288103201 |
| controls_v1 | planted.measures.length.lo | 5.273118279569893 |
| controls_v1 | planted.measures.length.hi | 5.56981981981982 |
| controls_v1 | planted.measures.length.p | 0.017982017982017984 |
| controls_v1 | planted.measures.edge_tv.value | 0.1278868901651136 |
| controls_v1 | planted.measures.edge_tv.median | 0.12483887094516065 |
| controls_v1 | planted.measures.edge_tv.lo | 0.08860357251888584 |
| controls_v1 | planted.measures.edge_tv.hi | 0.16418936549806684 |
| controls_v1 | planted.measures.edge_tv.p | 0.43756243756243757 |
| controls_v1 | planted.measures.h2.value | 2.491753845300455 |
| controls_v1 | planted.measures.h2.median | 2.4896418594640934 |
| controls_v1 | planted.measures.h2.lo | 2.433941353139942 |
| controls_v1 | planted.measures.h2.hi | 2.540255760492275 |
| controls_v1 | planted.measures.h2.p | 0.929070929070929 |
| controls_v1 | planted.measures.found.value | 0.5778491171749599 |
| controls_v1 | planted.measures.found.median | 0.6342853858373045 |
| controls_v1 | planted.measures.found.lo | 0.5950413223140496 |
| controls_v1 | planted.measures.found.hi | 0.67170626349892 |
| controls_v1 | planted.measures.found.p | 0.005994005994005994 |
| controls_v1 | planted.measures.neighbors.value | 0.9036918138041734 |
| controls_v1 | planted.measures.neighbors.median | 0.9145833333333333 |
| controls_v1 | planted.measures.neighbors.lo | 0.8872651356993737 |
| controls_v1 | planted.measures.neighbors.hi | 0.9379014989293362 |
| controls_v1 | planted.measures.neighbors.p | 0.4115884115884116 |
| controls_v1 | planted.replaced | 623 |
| controls_v1 | planted.differ_at_05.0 | length |
| controls_v1 | planted.differ_at_05.1 | found |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.length.value | 5.833065810593901 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.length.p | 0.001998001998001998 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.edge_tv.value | 0.9812618937433742 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.edge_tv.p | 0.000999000999000999 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.h2.value | 3.6014367393027986 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.h2.p | 0.001998001998001998 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.found.value | 0.04333868378812199 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.found.p | 0.001998001998001998 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.neighbors.value | 0.24558587479935795 |
| controls_v1 | power_not_a_gate.glyphs_shuffled_in_word.neighbors.p | 0.001998001998001998 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.length.value | 4.950877192982456 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.length.p | 0.001998001998001998 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.edge_tv.value | 1.0847273837651197 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.edge_tv.p | 0.000999000999000999 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.h2.value | 2.656590911437474 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.h2.p | 0.001998001998001998 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.found.value | 0.256140350877193 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.found.p | 0.001998001998001998 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.neighbors.value | 0.7824561403508772 |
| controls_v1 | power_not_a_gate.last_glyph_dropped.neighbors.p | 0.001998001998001998 |
| controls_v1 | cut_size | 393 |
| controls | version | v2 |
| controls | calibration.length.hits | 54 |
| controls | calibration.length.of | 1000 |
| controls | calibration.length.passed | true |
| controls | calibration.edge_tv.hits | 36 |
| controls | calibration.edge_tv.of | 1000 |
| controls | calibration.edge_tv.passed | true |
| controls | calibration.h2.hits | 23 |
| controls | calibration.h2.of | 1000 |
| controls | calibration.h2.passed | true |
| controls | calibration.found.hits | 71 |
| controls | calibration.found.of | 1000 |
| controls | calibration.found.passed | true |
| controls | calibration.neighbors.hits | 41 |
| controls | calibration.neighbors.of | 1000 |
| controls | calibration.neighbors.passed | true |
| controls | planted.measures.length.value | 5.552036199095022 |
| controls | planted.measures.length.median | 5.410929288103201 |
| controls | planted.measures.length.lo | 5.273118279569893 |
| controls | planted.measures.length.hi | 5.56981981981982 |
| controls | planted.measures.length.p | 0.07992007992007992 |
| controls | planted.measures.edge_tv.value | 0.13706095705450455 |
| controls | planted.measures.edge_tv.median | 0.12483887094516065 |
| controls | planted.measures.edge_tv.lo | 0.08860357251888584 |
| controls | planted.measures.edge_tv.hi | 0.16418936549806684 |
| controls | planted.measures.edge_tv.p | 0.25274725274725274 |
| controls | planted.measures.h2.value | 2.440128260043422 |
| controls | planted.measures.h2.median | 2.4896418594640934 |
| controls | planted.measures.h2.lo | 2.433941353139942 |
| controls | planted.measures.h2.hi | 2.540255760492275 |
| controls | planted.measures.h2.p | 0.08591408591408592 |
| controls | planted.measures.found.value | 0.6312217194570136 |
| controls | planted.measures.found.median | 0.6342853858373045 |
| controls | planted.measures.found.lo | 0.5950413223140496 |
| controls | planted.measures.found.hi | 0.67170626349892 |
| controls | planted.measures.found.p | 0.9050949050949051 |
| controls | planted.measures.neighbors.value | 0.920814479638009 |
| controls | planted.measures.neighbors.median | 0.9145833333333333 |
| controls | planted.measures.neighbors.lo | 0.8872651356993737 |
| controls | planted.measures.neighbors.hi | 0.9379014989293362 |
| controls | planted.measures.neighbors.p | 0.6033966033966034 |
| controls | planted.replaced | 442 |
| controls | planted.passed | true |
| controls | power_not_a_gate.glyphs_shuffled_in_word.length.value | 5.833065810593901 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.length.p | 0.001998001998001998 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.edge_tv.value | 0.9812618937433742 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.edge_tv.p | 0.000999000999000999 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.h2.value | 3.6014367393027986 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.h2.p | 0.001998001998001998 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.found.value | 0.04333868378812199 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.found.p | 0.001998001998001998 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.neighbors.value | 0.24558587479935795 |
| controls | power_not_a_gate.glyphs_shuffled_in_word.neighbors.p | 0.001998001998001998 |
| controls | power_not_a_gate.last_glyph_dropped.length.value | 4.950877192982456 |
| controls | power_not_a_gate.last_glyph_dropped.length.p | 0.001998001998001998 |
| controls | power_not_a_gate.last_glyph_dropped.edge_tv.value | 1.0847273837651197 |
| controls | power_not_a_gate.last_glyph_dropped.edge_tv.p | 0.000999000999000999 |
| controls | power_not_a_gate.last_glyph_dropped.h2.value | 2.656590911437474 |
| controls | power_not_a_gate.last_glyph_dropped.h2.p | 0.001998001998001998 |
| controls | power_not_a_gate.last_glyph_dropped.found.value | 0.256140350877193 |
| controls | power_not_a_gate.last_glyph_dropped.found.p | 0.001998001998001998 |
| controls | power_not_a_gate.last_glyph_dropped.neighbors.value | 0.7824561403508772 |
| controls | power_not_a_gate.last_glyph_dropped.neighbors.p | 0.001998001998001998 |
| controls | cut_size | 393 |
| t604 | tokens | 964 |
| t604 | label_oneoffs | 623 |
| t604 | null_oneoff_median | 462.0 |
| t604 | cut_size | 393 |
| t604 | labels.length.value | 5.833065810593901 |
| t604 | labels.length.median | 5.410929288103201 |
| t604 | labels.length.lo | 5.273118279569893 |
| t604 | labels.length.hi | 5.56981981981982 |
| t604 | labels.length.p | 0.001998001998001998 |
| t604 | labels.edge_tv.value | 0.519302996717379 |
| t604 | labels.edge_tv.median | 0.12483887094516065 |
| t604 | labels.edge_tv.lo | 0.08860357251888584 |
| t604 | labels.edge_tv.hi | 0.16418936549806684 |
| t604 | labels.edge_tv.p | 0.000999000999000999 |
| t604 | labels.h2.value | 2.548634172674065 |
| t604 | labels.h2.median | 2.4896418594640934 |
| t604 | labels.h2.lo | 2.433941353139942 |
| t604 | labels.h2.hi | 2.540255760492275 |
| t604 | labels.h2.p | 0.027972027972027972 |
| t604 | labels.found.value | 0.3756019261637239 |
| t604 | labels.found.median | 0.6342853858373045 |
| t604 | labels.found.lo | 0.5950413223140496 |
| t604 | labels.found.hi | 0.67170626349892 |
| t604 | labels.found.p | 0.001998001998001998 |
| t604 | labels.neighbors.value | 0.8025682182985554 |
| t604 | labels.neighbors.median | 0.9145833333333333 |
| t604 | labels.neighbors.lo | 0.8872651356993737 |
| t604 | labels.neighbors.hi | 0.9379014989293362 |
| t604 | labels.neighbors.p | 0.001998001998001998 |
| t604 | components.first_tv | 0.3983556619158504 |
| t604 | components.last_tv | 0.11156192473423243 |
| t604 | components.null_first_tv | 0.0645084956326015 |
| t604 | components.null_last_tv | 0.04869809416929091 |
| t604 | differ_at_01.0 | length |
| t604 | differ_at_01.1 | edge_tv |
| t604 | differ_at_01.2 | found |
| t604 | differ_at_01.3 | neighbors |
| t604 | verdict | refuted |
| t604 | glyph_shares.first.0.0 | o |
| t604 | glyph_shares.first.0.1 | 0.5184590690208668 |
| t604 | glyph_shares.first.0.2 | 0.20606347702510658 |
| t604 | glyph_shares.first.1.0 | ch |
| t604 | glyph_shares.first.1.1 | 0.08025682182985554 |
| t604 | glyph_shares.first.1.2 | 0.14863002883352908 |
| t604 | glyph_shares.first.2.0 | q |
| t604 | glyph_shares.first.2.1 | 0.014446227929373997 |
| t604 | glyph_shares.first.2.2 | 0.12806369765676204 |
| t604 | glyph_shares.first.3.0 | y |
| t604 | glyph_shares.first.3.1 | 0.09470304975922954 |
| t604 | glyph_shares.first.3.2 | 0.07735302579011008 |
| t604 | glyph_shares.first.4.0 | sh |
| t604 | glyph_shares.first.4.1 | 0.01765650080256822 |
| t604 | glyph_shares.first.4.2 | 0.07517266590094504 |
| t604 | glyph_shares.first.5.0 | d |
| t604 | glyph_shares.first.5.1 | 0.09951845906902086 |
| t604 | glyph_shares.first.5.2 | 0.06974988589882525 |
| t604 | glyph_shares.first.6.0 | l |
| t604 | glyph_shares.first.6.1 | 0.012841091492776886 |
| t604 | glyph_shares.first.6.2 | 0.051089206569632 |
| t604 | glyph_shares.first.7.0 | t |
| t604 | glyph_shares.first.7.1 | 0.011235955056179775 |
| t604 | glyph_shares.first.7.2 | 0.043669926391223184 |
| t604 | glyph_shares.first.8.0 | k |
| t604 | glyph_shares.first.8.1 | 0.016051364365971106 |
| t604 | glyph_shares.first.8.2 | 0.04186161203870139 |
| t604 | glyph_shares.first.9.0 | s |
| t604 | glyph_shares.first.9.1 | 0.05778491171749599 |
| t604 | glyph_shares.first.9.2 | 0.034792746842479814 |
| t604 | glyph_shares.first.10.0 | a |
| t604 | glyph_shares.first.10.1 | 0.04173354735152488 |
| t604 | glyph_shares.first.10.2 | 0.03165199033546827 |
| t604 | glyph_shares.first.11.0 | p |
| t604 | glyph_shares.first.11.1 | 0.0016051364365971107 |
| t604 | glyph_shares.first.11.2 | 0.0292099007373856 |
| t604 | glyph_shares.last.0.0 | y |
| t604 | glyph_shares.last.0.1 | 0.39486356340288925 |
| t604 | glyph_shares.last.0.2 | 0.41741562461470577 |
| t604 | glyph_shares.last.1.0 | r |
| t604 | glyph_shares.last.1.1 | 0.12841091492776885 |
| t604 | glyph_shares.last.1.2 | 0.14649076699783045 |
| t604 | glyph_shares.last.2.0 | n |
| t604 | glyph_shares.last.2.1 | 0.0738362760834671 |
| t604 | glyph_shares.last.2.2 | 0.13590477364706288 |
| t604 | glyph_shares.last.3.0 | l |
| t604 | glyph_shares.last.3.1 | 0.1508828250401284 |
| t604 | glyph_shares.last.3.2 | 0.12376138037546316 |
| t604 | glyph_shares.last.4.0 | m |
| t604 | glyph_shares.last.4.1 | 0.06581059390048154 |
| t604 | glyph_shares.last.4.2 | 0.04326543502289594 |
| t604 | glyph_shares.last.5.0 | s |
| t604 | glyph_shares.last.5.1 | 0.0593900481540931 |
| t604 | glyph_shares.last.5.2 | 0.04232666895950544 |
| t604 | glyph_shares.last.6.0 | o |
| t604 | glyph_shares.last.6.1 | 0.028892455858747994 |
| t604 | glyph_shares.last.6.2 | 0.03442070130583657 |
| t604 | glyph_shares.last.7.0 | d |
| t604 | glyph_shares.last.7.1 | 0.04333868378812199 |
| t604 | glyph_shares.last.7.2 | 0.030442842341377736 |
| t604 | glyph_shares.last.8.0 | g |
| t604 | glyph_shares.last.8.1 | 0.019261637239165328 |
| t604 | glyph_shares.last.8.2 | 0.0072505618536519946 |
| t604 | glyph_shares.last.9.0 | e |
| t604 | glyph_shares.last.9.1 | 0.004815409309791332 |
| t604 | glyph_shares.last.9.2 | 0.003473867045633981 |
| t604 | glyph_shares.last.10.0 | k |
| t604 | glyph_shares.last.10.1 | 0.0032102728731942215 |
| t604 | glyph_shares.last.10.2 | 0.0029979948476019287 |
| t604 | glyph_shares.last.11.0 | a |
| t604 | glyph_shares.last.11.1 | 0.009630818619582664 |
| t604 | glyph_shares.last.11.2 | 0.0025415901485802785 |
| t604 | length_dist.labels.0.0 | 1 |
| t604 | length_dist.labels.0.1 | 2 |
| t604 | length_dist.labels.1.0 | 2 |
| t604 | length_dist.labels.1.1 | 11 |
| t604 | length_dist.labels.2.0 | 3 |
| t604 | length_dist.labels.2.1 | 30 |
| t604 | length_dist.labels.3.0 | 4 |
| t604 | length_dist.labels.3.1 | 84 |
| t604 | length_dist.labels.4.0 | 5 |
| t604 | length_dist.labels.4.1 | 139 |
| t604 | length_dist.labels.5.0 | 6 |
| t604 | length_dist.labels.5.1 | 154 |
| t604 | length_dist.labels.6.0 | 7 |
| t604 | length_dist.labels.6.1 | 114 |
| t604 | length_dist.labels.7.0 | 8 |
| t604 | length_dist.labels.7.1 | 51 |
| t604 | length_dist.labels.8.0 | 9 |
| t604 | length_dist.labels.8.1 | 24 |
| t604 | length_dist.labels.9.0 | 10 |
| t604 | length_dist.labels.9.1 | 11 |
| t604 | length_dist.labels.10.0 | 11 |
| t604 | length_dist.labels.10.1 | 3 |
| t604 | length_dist.null_mean_share.0.0 | 1 |
| t604 | length_dist.null_mean_share.0.1 | 0.00511346307339896 |
| t604 | length_dist.null_mean_share.1.0 | 2 |
| t604 | length_dist.null_mean_share.1.1 | 0.02208263304413282 |
| t604 | length_dist.null_mean_share.2.0 | 3 |
| t604 | length_dist.null_mean_share.2.1 | 0.09318659165190381 |
| t604 | length_dist.null_mean_share.3.0 | 4 |
| t604 | length_dist.null_mean_share.3.1 | 0.1868057943929277 |
| t604 | length_dist.null_mean_share.4.0 | 5 |
| t604 | length_dist.null_mean_share.4.1 | 0.24569930501028533 |
| t604 | length_dist.null_mean_share.5.0 | 6 |
| t604 | length_dist.null_mean_share.5.1 | 0.21123966870642796 |
| t604 | length_dist.null_mean_share.6.0 | 7 |
| t604 | length_dist.null_mean_share.6.1 | 0.12827351403498527 |
| t604 | length_dist.null_mean_share.7.0 | 8 |
| t604 | length_dist.null_mean_share.7.1 | 0.059996668894613775 |
| t604 | length_dist.null_mean_share.8.0 | 9 |
| t604 | length_dist.null_mean_share.8.1 | 0.027297759723474993 |
| t604 | length_dist.null_mean_share.9.0 | 10 |
| t604 | length_dist.null_mean_share.9.1 | 0.010821766394337986 |
| t604 | length_dist.null_mean_share.10.0 | 11 |
| t604 | length_dist.null_mean_share.10.1 | 0.0056736944338094215 |
| t604 | length_dist.null_mean_share.11.0 | 12 |
| t604 | length_dist.null_mean_share.11.1 | 0.0022409254416418454 |
| t604 | length_dist.null_mean_share.12.0 | 13 |
| t604 | length_dist.null_mean_share.12.1 | 0.0009452552297273036 |
| t604 | length_dist.null_mean_share.13.0 | 14 |
| t604 | length_dist.null_mean_share.13.1 | 0.0003655563703064401 |
| t604 | length_dist.null_mean_share.14.0 | 15 |
| t604 | length_dist.null_mean_share.14.1 | 0.00012113110495361328 |
| t604 | length_dist.null_mean_share.15.0 | 17 |
| t604 | length_dist.null_mean_share.15.1 | 0.0000584024970312064 |
| t604 | length_dist.null_mean_share.16.0 | 18 |
| t604 | length_dist.null_mean_share.16.1 | 0.00007786999604160854 |
| t604_explore | sections.P | 234 |
| t604_explore | sections.B | 120 |
| t604_explore | sections.T | 60 |
| t604_explore | sections.C | 55 |
| t604_explore | sections.H | 30 |
| t604_explore | tokens | 499 |
| t604_explore | label_oneoffs | 344 |
| t604_explore | null_oneoff_median | 270.0 |
| t604_explore | cut | 237 |
| t604_explore | labels.length.value | 5.630813953488372 |
| t604_explore | labels.length.median | 5.291512915129151 |
| t604_explore | labels.length.lo | 5.103053435114504 |
| t604_explore | labels.length.hi | 5.470394736842105 |
| t604_explore | labels.length.p | 0.001998001998001998 |
| t604_explore | labels.edge_tv.value | 0.4812633094503497 |
| t604_explore | labels.edge_tv.median | 0.15303243178664916 |
| t604_explore | labels.edge_tv.lo | 0.11079852347646126 |
| t604_explore | labels.edge_tv.hi | 0.2083877503026188 |
| t604_explore | labels.edge_tv.p | 0.000999000999000999 |
| t604_explore | labels.h2.value | 2.4902097735194713 |
| t604_explore | labels.h2.median | 2.3826564393250074 |
| t604_explore | labels.h2.lo | 2.317450054132598 |
| t604_explore | labels.h2.hi | 2.4524675240517877 |
| t604_explore | labels.h2.p | 0.003996003996003996 |
| t604_explore | labels.found.value | 0.4331395348837209 |
| t604_explore | labels.found.median | 0.6886446886446886 |
| t604_explore | labels.found.lo | 0.6398467432950191 |
| t604_explore | labels.found.hi | 0.7398373983739838 |
| t604_explore | labels.found.p | 0.001998001998001998 |
| t604_explore | labels.neighbors.value | 0.7965116279069767 |
| t604_explore | labels.neighbors.median | 0.920863309352518 |
| t604_explore | labels.neighbors.lo | 0.8892857142857142 |
| t604_explore | labels.neighbors.hi | 0.95 |
| t604_explore | labels.neighbors.p | 0.001998001998001998 |
| t604_explore | calibration_p05_of_300.length | 18 |
| t604_explore | calibration_p05_of_300.edge_tv | 6 |
| t604_explore | calibration_p05_of_300.h2 | 7 |
| t604_explore | calibration_p05_of_300.found | 17 |
| t604_explore | calibration_p05_of_300.neighbors | 17 |
| t604_explore | per_section.P.label_tokens | 234 |
| t604_explore | per_section.P.label_oneoffs | 207 |
| t604_explore | per_section.P.null_oneoff_median | 143.0 |
| t604_explore | per_section.P.length.value | 5.797101449275362 |
| t604_explore | per_section.P.length.null_median | 5.221998043531427 |
| t604_explore | per_section.P.length.p | 0.003992015968063872 |
| t604_explore | per_section.P.found.value | 0.3864734299516908 |
| t604_explore | per_section.P.found.null_median | 0.6891891891891891 |
| t604_explore | per_section.P.found.p | 0.003992015968063872 |
| t604_explore | per_section.P.neighbors.value | 0.7584541062801933 |
| t604_explore | per_section.P.neighbors.null_median | 0.92 |
| t604_explore | per_section.P.neighbors.p | 0.003992015968063872 |
