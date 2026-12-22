# T773: is the line-above reuse a line effect or clustering by running word distance? (issue #376, exploratory)

**Call: distance** (ZL3b-n section B, both gates passed: 17 of 20 and 17 of 20). Reuse (equal or one glyph edit) of a mid-line word with the earlier word D = 3..12 words back, per D bin, has O/E 1.195 when that word is in the line above, 1.225 in the same line and 0.926 two lines above. The line above minus the same line (d2) is -0.004, interval [-0.128, +0.095]. The line above minus two lines above (d1) is +0.264, interval [-0.010, +0.458]. Both intervals hold 0. IT2a-n B agrees (d1 +0.171 [-0.133, +0.423], d2 +0.029 [-0.142, +0.171], gates 16 and 18, call distance).

The call is weak. d1's lower end is -0.010, and the line plant's mean d1 is +0.304, inside d1's interval. Two above exists only at D >= 7 and its candidates are mostly line-final words, so d1 rests on three D bins (7-8: 271 pairs, 9-10: 841, 11-12: 2,320 in ZL3b B). The line above does not beat the same line, which is the clean result: reuse is as strong inside the line as across it, so no extra pull from the line above shows up in d2. Section A is mixed in ZL3b (d1 +0.325 [+0.116, +0.499], d2 +0.085 [-0.004, +0.232]) and untestable in IT2a (gate (a) 12 of 20).

Beside, aligned partner against unaligned line-above pairs at matched D: B reads 1.304 against 1.181 in ZL3b (d3 +0.233 [+0.103, +0.367]) and 1.308 against 1.182 in IT2a (+0.274 [+0.083, +0.434]). A shows no difference (-0.073 and -0.060, intervals hold 0). So in B the word physically above (the offset partner) carries extra reuse beyond line-above distance. No gate covers this contrast, so it is not a rule call.

Inner variant (candidates that are not the first or last word of their line): only ZL3b A is testable (gate (a) 19 of 20) and it is mixed (d1 +0.378 [+0.246, +0.515]). ZL3b B inner is untestable (gate (a) 7 of 20), IT2a B inner 13 of 20, IT2a A inner 11 of 20.

## Amendments, before any observed reuse

Plan and counts: `d3131920`. The gate plants changed twice. Neither run saw an observed reuse value.

1. Gate (b)'s all-class plant picked one candidate uniformly among a unit's pairs, so it was not class-neutral (same line 1.43, line above 1.31, two above 1.22 in ZL3b B). Amended to draw one distance D per unit (`2e587a17`, first run in `amend1/`).
2. Still not neutral in O/E terms: 1.33, 1.31 and 1.24, mean d1 +0.10, because classes differ in expected reuse per pair and equal excess gives a lower O/E in the commoner-word class. Amended to expectation-weighted plants (`788b4095`, second run in `amend2/`). Gates in `55ebe5cd`, scores after.

Gate (a) has little margin in ZL3b B (17 of 20 at O/E 1.30, intervals about ±0.2); the inner variants fail it. The rule and thresholds did not change.

![intervals](t773.svg)

Files: `plan.md`, `count*.json`, `gate_*.json`, `score_*.json`, `tables.md`, `t773.svg`, `amend1/`, `amend2/`, fixture and mutation logs. All runs exit 0 except the seven mutation runs, which must exit 1.

* Fixture mutations lowgate, nodmatch, linecls, d1flip, plantall, gateb and plantflat each fail it as required.
* Every table (pairs by D bin and class, gates, d1 and d2 by cell, O/E by D bin and class, beside) is in `tables.md`, for all candidates and for inner candidates.

## Gates, all candidates (20 copies each, reuse O/E 1.30 planted)

| Cell | Line plant: line effect (need 16) | All-class plant: distance (need 16) | All-class: line effect (limit 4) | Testable |
|---|---:|---:|---:|:---:|
| ZL3b B | 17 | 17 | 0 | yes |
| ZL3b A | 19 | 20 | 0 | yes |
| IT2a B | 16 | 18 | 0 | yes |
| IT2a A | 12 | 17 | 0 | no |

## Reuse O/E by class and the two differences, all candidates

| Cell | Same line | Line above | Two above | d1 above - two | 95% interval | d2 above - same | 95% interval | Call |
|---|---:|---:|---:|---:|---|---:|---|---|
| ZL3b B | 1.225 | 1.195 | 0.926 | +0.264 | [-0.010, +0.458] | -0.004 | [-0.128, +0.095] | distance |
| ZL3b A | 1.167 | 1.157 | 0.834 | +0.325 | [+0.116, +0.499] | +0.085 | [-0.004, +0.232] | mixed |
| IT2a B | 1.227 | 1.197 | 0.977 | +0.171 | [-0.133, +0.423] | +0.029 | [-0.142, +0.171] | distance |
| IT2a A | 1.158 | 1.133 | 0.817 | +0.318 | [+0.132, +0.486] | -0.163 | [-0.450, +0.212] | untestable |

## Beside: aligned against unaligned line-above pairs at matched D, all candidates

| Cell | Pairs unaligned / aligned | O/E unaligned | O/E aligned | d3 | 95% interval |
|---|---|---:|---:|---:|---|
| ZL3b B | 79431 / 10151 | 1.181 | 1.304 | +0.233 | [+0.103, +0.367] |
| ZL3b A | 22772 / 3696 | 1.170 | 1.064 | -0.073 | [-0.251, +0.088] |
| IT2a B | 78730 / 10532 | 1.182 | 1.308 | +0.274 | [+0.083, +0.434] |
| IT2a A | 20872 / 3667 | 1.138 | 1.100 | -0.060 | [-0.232, +0.127] |
