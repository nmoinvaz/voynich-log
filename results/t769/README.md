# T769: is the vertical echo strongest where the word above starts squarely above? (issue #372, exploratory)

**Call: flat** (ZL3b-n section B, gate passed 20 of 20). Echo O/E with the offset partner is 1.119 where the word above starts within one glyph of the lower word (near, g <= 1) and 1.080 where it starts three or more glyphs earlier (far, g >= 3). The difference, +0.038, has a 95% interval of [-0.053, +0.126], which includes 0. The gate's strong plant (1.10 at g <= 1 only) moves the difference by +0.31, so a gradient of that size would have shown. Matched on the partner's glyph length, the difference is -0.011 [-0.072, +0.057].

IT2a-n B agrees (-0.018, [-0.105, +0.063], gate 20 of 20). ZL3b A is flat (+0.008, gate 19 of 20). IT2a A, one of four cells, is called reversed: -0.149, [-0.285, -0.002], gate 18 of 20; its length-matched value is -0.085 [-0.162, -0.006]. No other cell shows it, and the exploratory label stands.

Plan and gate were committed before any observed d (`plan.md`; commits f8a6215f, 4ec5a0b0). Files: `plan.md`, `count.json`, `gate_*.json`, `score_*.json`, `tables.md`, `repro.json`, `t769.svg`, logs.

* Units equal T768's in all four cells (`repro.json`).
* The gate's weak plant (far at half the near rate) was found in 6 of 20 copies in ZL3b B and 4 of 20 in IT2a B. The test sees a steep gradient and misses a shallow one; the observed +0.038 sits well under both.
* Far partners run about one glyph longer (5.79 against 4.66 in ZL3b B). Matching on length moves the difference by -0.049 in ZL3b B and does not create a gradient.
* Removing whole-word repeats leaves ZL3b B at +0.040 [-0.063, +0.131].

![difference](t769.svg)

## Split counts (units: partners differ)

| Cell | Units | Near g<=1 | Mid g=2 | Far g>=3 | Mean partner length near / mid / far |
|---|---:|---:|---:|---:|---|
| ZL3b B | 7989 | 2147 | 1246 | 4596 | 4.66 / 4.73 / 5.79 |
| ZL3b A | 2523 | 696 | 408 | 1419 | 4.20 / 4.30 / 5.41 |
| IT2a B | 7686 | 1993 | 1134 | 4559 | 4.74 / 4.77 / 5.78 |
| IT2a A | 2264 | 620 | 351 | 1293 | 4.30 / 4.31 / 5.44 |

## Gate: 1.10 planted on the offset partner, 20 copies per plant

| Cell | Strong (g<=1 only) found | Testable | Flat found | Flat <= 2 | Weak found | Mean d strong | False up | False down |
|---|---:|:---:|---:|:---:|---:|---:|---:|---:|
| ZL3b B | 20 | yes | 0 | yes | 6 | +0.314 | 1 | 1 |
| ZL3b A | 19 | yes | 0 | yes | 0 | +0.231 | 2 | 0 |
| IT2a B | 20 | yes | 0 | yes | 4 | +0.295 | 1 | 1 |
| IT2a A | 18 | yes | 0 | yes | 0 | +0.238 | 0 | 0 |

## Echo O/E by gap bin and near minus far

| Cell | O/E near | O/E mid | O/E far | Near - far | 95% interval | Call |
|---|---:|---:|---:|---:|---|---|
| ZL3b B | 1.119 | 1.066 | 1.080 | +0.038 | [-0.053, +0.126] | flat |
| ZL3b A | 1.079 | 1.063 | 1.071 | +0.008 | [-0.133, +0.139] | flat |
| IT2a B | 1.090 | 1.024 | 1.108 | -0.018 | [-0.105, +0.063] | flat |
| IT2a A | 0.967 | 1.024 | 1.116 | -0.149 | [-0.285, -0.002] | reversed |

## Beside: whole-word repeats removed, and far matched to near on the partner's length

| Cell | Words differ: near | far | near - far | 95% interval | Length matched near - far | 95% interval |
|---|---:|---:|---:|---|---:|---|
| ZL3b B | 1.105 | 1.065 | +0.040 | [-0.063, +0.131] | -0.011 | [-0.072, +0.057] |
| ZL3b A | 1.110 | 1.069 | +0.042 | [-0.116, +0.198] | +0.005 | [-0.068, +0.080] |
| IT2a B | 1.060 | 1.099 | -0.039 | [-0.132, +0.053] | -0.035 | [-0.112, +0.038] |
| IT2a A | 0.974 | 1.121 | -0.147 | [-0.294, +0.007] | -0.085 | [-0.162, -0.006] |

## Beside: O/E by gap g (strata with the gap)

| Cell | g=0 | g=1 | g=2 | g=3 | g=4 | g=5 | g>=6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b B | 1.16 (1039) | 1.05 (1108) | 1.07 (1246) | 0.96 (1242) | 1.10 (1219) | 1.04 (1024) | 1.05 (1111) |
| ZL3b A | 1.00 (330) | 1.10 (366) | 1.06 (408) | 0.98 (425) | 1.06 (429) | 1.00 (302) | 1.14 (263) |
| IT2a B | 1.10 (978) | 1.04 (1015) | 1.02 (1134) | 1.08 (1206) | 1.12 (1200) | 1.01 (1050) | 1.07 (1103) |
| IT2a A | 1.04 (290) | 0.92 (330) | 1.02 (351) | 0.99 (362) | 1.10 (400) | 1.06 (285) | 1.12 (246) |
