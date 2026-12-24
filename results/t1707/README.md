# T1707 · Independent recount of T1286 (conjugate herbal leaves)

**Supported.** A runner who did not write T1286 rebuilt the leaves, pairs, cosine, D, the 20,000-draw
null and the 5% planted control from the T1286 README and plan. Every deciding value matched.
The plan with its tolerances is [plan.md](plan.md). It was written before any count
(sha256 `eb578b09...` then amended once, before counting, for C4).

## Result (committed loader: `{..}` contents kept)

| Value | T1286 | Recount | Match |
|---|---|---|---|
| Eligible leaves, each reading | 60 | 60 | exact |
| Eligible conjugates | 29 (A3 B3 C4 D4 E4 F4 G4 H0 O1 Q2) | same per quire | exact |
| Other eligible pairs | 96 (A18 B18 C24 D12 E8 F4 G12 H0 O0 Q0) | same per quire | exact |
| Matched conjugates | 13 (A3 B2 C3 D2 E1 F0 G2) | same per quire | exact |
| Pairs in matched pools | 37 | 37 distinct, 37 summed | exact |
| Unmatched conjugates | 16 | 16 | exact |
| Matched hand and language | hand 1, Currier A | hand 1, Currier A | exact |
| D, ZL3b | 0.0678697697 | 0.0678697697 | exact |
| D, IT2a | 0.0686256004 | 0.0686256004 | exact |
| Upper / lower hits of 20,000 | 0 / 20,000, both | 0 / 20,000, both | within rule |
| Upper p, lower p | 1/20,001, 1 | 1/20,001, 1 | follows |
| Gate detections, ZL3b | 20/20 | 20/20 | within rule |
| Gate detections, IT2a | 20/20 | 20/20 | within rule |
| Gate pass (16/20 needed) | both pass | both pass | exact |
| Positive contrasts (corroboration) | 9/13, 10/13 | 9/13, 10/13 | exact |
| Max pseudo-D (corroboration) | 0.0499026001, 0.0454500237 | same | exact |

D exceeds the max possible pseudo-D in both readings, so the floor p holds for any draws.
The p rows therefore do not depend on Monte Carlo noise. The gate detections do depend on
draws and agree: 20/20 against 20/20 (pooled rule, tolerance 4.4 trials). The call follows:
D > 0 and upper p < .01 in both readings.

Context counts, committed loader: ZL3b has 4,130 P lines and 34,780 accepted tokens in total;
IT2a 4,118 and 34,411. The 60 eligible leaves hold 11,099 (ZL3b) and 11,007 (IT2a) tokens.
The T1286 README prints no line or token counts, so no row compares them.

## Loader

The logged values reproduce with the committed loader, which keeps letters inside `{...}`.
The pre-T796 loader (contents deleted) was also run: ZL3b D 0.0665121063, 10/13 positive,
max pseudo-D 0.0463502629 ([scores.csv](scores.csv):4). These three values differ from the logged ones,
so the logged run did not use that loader. IT2a has no braces and is unchanged. The gate was not
run under the alternative loader because the primary reproduces. The three fails in
[checks.csv](checks.csv) are these alternative-loader rows and are not deciding.

## Unstated steps

| Step | Recount convention | T1286 code (read after counting) | Effect |
|---|---|---|---|
| `<!..>`, `<@..>`, `<%>`, `<$>` | removed, no split | same | none |
| `[a:b]` | first alternative | same | none |
| `{..}` | contents kept, apostrophe token dropped | same | none |
| Leaf rank | any leaf with a header | any leaf with a header, herbal quires only | none |
| Known hand | any digit | 1 to 5 | none here |
| Sheet-number check from F letter | not done (folio order vs F order only) | checked | none |
| Random calls in the plant | coin, sample, choice order is mine | `randrange(2)`, sample, choice | planted D differs (ZL3b mean .0899 vs .0934); both 20/20 |
| Null draw | `randrange` per target | `choice` per pool, same seeds | identical streams, same hits |
| Pairs in matched pools | distinct and summed both given | not stated | both 37 |

None is a failing check. The plan leaves the order of random calls open, so no draw-level
match of the planted trials is possible or required.

## Checks

Ledger of 134 leaves per reading (tokens, eligibility) and all 29 conjugate pools match
`results/t1286/control/leaves.csv` and `pairs.csv`. This comparison was made after the recount and
the blind rows ([blind.csv](blind.csv)) were saved. Hash seeds 0 to 4 and a repeat run give
byte-identical output, since every iteration is sorted. Python 3.13.17 here, 3.10.21 there.

Disclosure: the first rows of `results/t1286/contrasts.csv` and `audit.csv` were shown by mistake
before counting. They were not used as targets.

## Scope

This reproduces numbers, not the physical claim. Both readings cover the same leaves, all hand 1
and Currier A, 13 pairs. The test does not say whether the scribe wrote a sheet flat or in reading
order. The gate checks detection on a corpus that already meets the cutoff and does not calibrate
false positives.

## Files

`scripts/t1707_recount.py` (counts, null, gate), `scripts/t1707_judge.py` (blind.csv),
`counts.csv`, `leaves.csv`, `pairs.csv`, `scores.csv`, `gate.csv`, `trials.csv`, `context.csv`,
`blind.csv`, `checks.csv`, `notes.txt`.
