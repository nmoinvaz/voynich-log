# T768: does the vertical echo follow the word above or the word with the same index? (issue #371)

**Call: neither** (ZL3b-n section B, gate passed 19 of 20). Among mid-line words whose two partners differ, the echo O/E is 1.106 with the offset partner and 1.053 with the index partner. The difference, +0.053, has a 95% interval of [-0.009, +0.113], which includes 0. IT2a-n B agrees (+0.049, [-0.011, +0.110], gate 17 of 20). Both section A cells failed the gate and are untestable.

The point estimates lean to the word above, and the interval's lower edge sits just under 0. A plant of 1.10 on the offset partner gives a mean difference near +0.10; the interval holds both 0 and that value, so the data neither separate the two partners nor exclude a full-size glance echo.

Plan and gate were committed before any rate (`plan.md`; commits f396b36c, e095c099). Files: `plan.md`, `gate_*.json`, `score_*.json`, `tables.md`, `repro.json`, `t768.svg`, logs.

* Pairing reproduces item 6's d = 0 list row for row in all four cells (`repro.json`).
* The index partner keeps an O/E above 1 (1.053) where it is a different word than the offset partner; the offset plant leaves it at 1.00, so that rate is not a spillover of the offset echo.

![difference](t768.svg)

## Gate: planted offset-partner echo of 1.10, 20 copies per cell

| Cell | Units | Pages | q | Planted O/E offset (mean) | Detected of 20 | Testable | False up | False down | Index-echo plant detected of 20 |
|---|---:|---:|---:|---:|---:|:---:|---:|---:|---:|
| ZL3b B | 7989 | 73 | 0.023 | 1.104 | 19 | yes | 1 | 0 | 19 |
| ZL3b A | 2523 | 89 | 0.021 | 1.094 | 10 | no | 0 | 0 | 13 |
| IT2a B | 7686 | 74 | 0.022 | 1.098 | 17 | yes | 1 | 1 | 19 |
| IT2a A | 2264 | 87 | 0.023 | 1.087 | 6 | no | 0 | 1 | 14 |

## Words whose two partners differ

| Cell | Non-first words | Mid-line with both partners | Partners differ | Share |
|---|---:|---:|---:|---:|
| ZL3b B | 14842 | 12606 | 7989 | 63.4% |
| ZL3b A | 5142 | 4074 | 2523 | 61.9% |
| IT2a B | 14663 | 12525 | 7686 | 61.4% |
| IT2a A | 4665 | 3717 | 2264 | 60.9% |

## Echo O/E by partner, and the paired difference

| Cell | Words | O/E offset | O/E index | Offset - index | 95% interval | Exchange z | Call |
|---|---:|---:|---:|---:|---|---:|---|
| ZL3b B | 7989 | 1.106 | 1.053 | +0.053 | [-0.009, +0.113] | 1.6 | neither |
| ZL3b A | 2523 | 1.038 | 0.981 | +0.057 | [-0.055, +0.172] | 1.0 | untestable |
| IT2a B | 7686 | 1.104 | 1.056 | +0.049 | [-0.011, +0.110] | 1.5 | neither |
| IT2a A | 2264 | 1.060 | 1.014 | +0.046 | [-0.060, +0.147] | 0.8 | untestable |

## Beside: every mid-line word with both partners

| Cell | Words | O/E offset | O/E index | Offset - index | 95% interval |
|---|---:|---:|---:|---:|---|
| ZL3b B | 12606 | 1.092 | 1.066 | +0.026 | [-0.011, +0.062] |
| ZL3b A | 4074 | 1.073 | 1.018 | +0.055 | [-0.018, +0.124] |
| IT2a B | 12525 | 1.101 | 1.073 | +0.028 | [-0.008, +0.066] |
| IT2a A | 3717 | 1.081 | 1.033 | +0.048 | [-0.015, +0.106] |
