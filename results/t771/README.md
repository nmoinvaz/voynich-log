# T771: does whole-word reuse follow the word physically above or the same word index? (issue #374, exploratory)

**Call: neither** (ZL3b-n section B, gates 19 and 20 of 20). Among mid-line words whose two partners differ, reuse (equal or one edit away) has O/E 1.282 with the offset partner and 1.173 with the index partner. The difference, +0.110, has a 95% interval of [-0.041, +0.263], which includes 0. IT2a-n B agrees (+0.069, [-0.078, +0.204], gates 20 and 20). Both A cells failed a gate (offset plant 14 and 10 of 20, index plant 16 and 13) and are untestable.

The point estimate leans to the word above, as in T768, and the interval holds 0 and the planted +0.29. The more telling number is the index partner: its reuse O/E is 1.17, above 1, though it is a different word from the offset partner. Reuse sits across the line above, not on one column: offset -1, offset, offset +1 and index read 1.22, 1.28, 1.15 and 1.15 on the 7,084 units where both neighbors exist.

Plan and expected counts were committed before any gate (`plan.md`, fba08726), the gates before any score (5950429f). Files: `plan.md`, `count.json`, `gate_*.json`, `score_*.json`, `tables.md`, `repro.json`, `t771.svg`, logs.

* Units equal T769's in all four cells (`repro.json`).
* Exact repeats alone: 94 hits against 68.9 expected with the offset partner (1.365) and 90 against 75.4 with the index partner (1.194), difference +0.170 [-0.132, +0.483]. STRUCTURE's 1.51 (T371, 186 hits) counts every pair, including those where the offset and index partner are the same word; on these units the offset value is 1.365.
* Exploratory, one of twelve unadjusted bin rows, not seen in IT2a B (+0.056): in ZL3b B with the word above starting within one glyph (n 2,147), offset 1.278 against index 1.040, difference +0.238 [+0.039, +0.456]. Far (n 4,596) is 1.265 against 1.237, so the offset partner's reuse does not fade with distance (as T769).

![difference](t771.svg)

## Units, split by T769's gap bins, and expected reuse counts under exchange (before any observed reuse)

| Cell | Units | Near | Mid | Far | E offset (both / exact / one edit) | E index (both / exact / one edit) |
|---|---:|---:|---:|---:|---|---|
| ZL3b B | 7989 | 2147 | 1246 | 4596 | 335 / 69 / 266 | 375 / 75 / 300 |
| ZL3b A | 2523 | 696 | 408 | 1419 | 97 / 17 / 81 | 129 / 29 / 100 |
| IT2a B | 7686 | 1993 | 1134 | 4559 | 326 / 66 / 259 | 364 / 72 / 292 |
| IT2a A | 2264 | 620 | 351 | 1293 | 85 / 16 / 69 | 120 / 25 / 95 |

## Gates: reuse O/E 1.30 planted on one partner, 20 copies each

| Cell | Offset plant found | Index plant found | Testable | q offset | q index | Mean d, offset plant | Mean d, index plant | False up | False down |
|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|
| ZL3b B | 19 | 20 | yes | 0.015 | 0.017 | +0.285 | -0.313 | 1 | 0 |
| ZL3b A | 14 | 16 | no | 0.018 | 0.023 | +0.280 | -0.323 | 2 | 0 |
| IT2a B | 20 | 20 | yes | 0.015 | 0.016 | +0.304 | -0.295 | 1 | 0 |
| IT2a A | 10 | 13 | no | 0.015 | 0.022 | +0.226 | -0.282 | 1 | 1 |

## Reuse (exact or one edit): offset partner against index partner

| Cell | Hits offset | E offset | O/E offset | Hits index | E index | O/E index | Offset - index | 95% interval | Call |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| ZL3b B | 429 | 334.5 | 1.282 | 440 | 375.2 | 1.173 | +0.110 | [-0.041, +0.263] | neither |
| ZL3b A | 94 | 97.1 | 0.968 | 131 | 129.5 | 1.012 | -0.044 | [-0.263, +0.161] | untestable |
| IT2a B | 405 | 325.7 | 1.244 | 427 | 363.5 | 1.175 | +0.069 | [-0.078, +0.204] | neither |
| IT2a A | 84 | 85.2 | 0.986 | 133 | 120.1 | 1.108 | -0.122 | [-0.359, +0.107] | untestable |

## Beside: exact repeats alone

| Cell | Hits offset | E offset | O/E offset | Hits index | E index | O/E index | Offset - index | 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL3b B | 94 | 68.9 | 1.365 | 90 | 75.4 | 1.194 | +0.170 | [-0.132, +0.483] |
| ZL3b A | 18 | 16.5 | 1.091 | 35 | 29.4 | 1.190 | -0.099 | [-0.636, +0.479] |
| IT2a B | 94 | 66.2 | 1.420 | 90 | 71.9 | 1.252 | +0.168 | [-0.193, +0.565] |
| IT2a A | 14 | 15.9 | 0.881 | 34 | 25.5 | 1.333 | -0.453 | [-0.960, +0.020] |

## Beside: one edit alone

| Cell | Hits offset | E offset | O/E offset | Hits index | E index | O/E index | Offset - index | 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL3b B | 335 | 265.7 | 1.261 | 350 | 299.8 | 1.167 | +0.094 | [-0.099, +0.279] |
| ZL3b A | 76 | 80.6 | 0.943 | 96 | 100.1 | 0.959 | -0.017 | [-0.240, +0.211] |
| IT2a B | 311 | 259.5 | 1.199 | 337 | 291.7 | 1.155 | +0.043 | [-0.138, +0.225] |
| IT2a A | 70 | 69.3 | 1.010 | 99 | 94.6 | 1.047 | -0.036 | [-0.286, +0.227] |

## Beside: reuse O/E by word position in the line above (units with both neighbors of the offset partner)

| Cell | Units | Offset -1 | Offset | Offset +1 | Index |
|---|---:|---:|---:|---:|---:|
| ZL3b B | 7084 | 1.219 [1.11, 1.34] | 1.275 [1.15, 1.40] | 1.153 [1.03, 1.29] | 1.152 [1.05, 1.26] |
| ZL3b A | 2096 | 1.038 [0.90, 1.18] | 0.986 [0.80, 1.17] | 1.091 [0.92, 1.27] | 1.021 [0.87, 1.17] |
| IT2a B | 6822 | 1.126 [1.00, 1.26] | 1.237 [1.14, 1.34] | 1.113 [1.01, 1.22] | 1.166 [1.06, 1.28] |
| IT2a A | 1863 | 0.965 [0.80, 1.13] | 1.004 [0.80, 1.21] | 1.170 [1.00, 1.35] | 1.099 [0.96, 1.25] |

## Beside: by gap bin (T769's cuts)

| Cell | Bin | Units | O/E offset | O/E index | Offset - index | 95% interval |
|---|---|---:|---:|---:|---:|---|
| ZL3b B | near g<=1 | 2147 | 1.278 | 1.040 | +0.238 | [+0.039, +0.456] |
| ZL3b B | mid g=2 | 1246 | 1.107 | 1.083 | +0.024 | [-0.278, +0.322] |
| ZL3b B | far g>=3 | 4596 | 1.265 | 1.237 | +0.028 | [-0.167, +0.229] |
| ZL3b A | near g<=1 | 696 | 0.874 | 1.085 | -0.211 | [-0.592, +0.180] |
| ZL3b A | mid g=2 | 408 | 1.148 | 1.022 | +0.126 | [-0.335, +0.621] |
| ZL3b A | far g>=3 | 1419 | 1.038 | 1.030 | +0.008 | [-0.260, +0.270] |
| IT2a B | near g<=1 | 1993 | 1.169 | 1.113 | +0.056 | [-0.190, +0.291] |
| IT2a B | mid g=2 | 1134 | 1.119 | 0.959 | +0.159 | [-0.091, +0.409] |
| IT2a B | far g>=3 | 4559 | 1.283 | 1.238 | +0.045 | [-0.158, +0.250] |
| IT2a A | near g<=1 | 620 | 0.954 | 1.130 | -0.177 | [-0.477, +0.092] |
| IT2a A | mid g=2 | 351 | 1.012 | 0.854 | +0.157 | [-0.157, +0.451] |
| IT2a A | far g>=3 | 1293 | 1.033 | 1.043 | -0.010 | [-0.355, +0.325] |
