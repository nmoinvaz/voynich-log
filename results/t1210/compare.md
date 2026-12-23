## Files

| File | Bytes equal |
|---|---|
| calib10.json | yes |
| calib6.json | yes |
| ctrl10.json | yes |
| diag6_0_5.json | yes |
| diag6_10_15.json | yes |
| diag6_5_10.json | yes |
| fixture.log | NO |
| fixture_mutate_plant.log | NO |
| gate.json | yes |
| gate10_IT2a_1A.jsonl | yes |
| gate10_IT2a_2B.jsonl | yes |
| gate10_IT2a_3A.jsonl | yes |
| gate10_IT2a_3B.jsonl | yes |
| gate10_IT2a_5B.jsonl | yes |
| gate10_IT2a_A-1A.jsonl | yes |
| gate10_ZL3b_1A.jsonl | yes |
| gate10_ZL3b_2B.jsonl | yes |
| gate10_ZL3b_3A.jsonl | yes |
| gate10_ZL3b_3B.jsonl | yes |
| gate10_ZL3b_5B.jsonl | yes |
| gate10_ZL3b_A-1A.jsonl | yes |
| gate_table.md | yes |
| logs/calib10.log | yes |
| logs/calib6.log | yes |
| logs/diag.done | absent |
| logs/diag6_0.log | yes |
| logs/diag6_10.log | yes |
| logs/diag6_5.log | yes |
| logs/g10.done | absent |
| logs/g10_IT2a_1A.log | yes |
| logs/g10_IT2a_2B.log | yes |
| logs/g10_IT2a_3A.log | yes |
| logs/g10_IT2a_3B.log | yes |
| logs/g10_IT2a_5B.log | yes |
| logs/g10_IT2a_A-1A.log | yes |
| logs/g10_ZL3b_1A.log | yes |
| logs/g10_ZL3b_2B.log | yes |
| logs/g10_ZL3b_3A.log | yes |
| logs/g10_ZL3b_3B.log | yes |
| logs/g10_ZL3b_5B.log | yes |
| logs/g10_ZL3b_A-1A.log | yes |
| logs/real_10_IT2a.log | yes |
| logs/real_10_ZL3b.log | yes |
| logs/real_6_IT2a.log | yes |
| logs/real_6_ZL3b.log | yes |
| logs/stage1.done | absent |
| real_10_IT2a.json | yes |
| real_10_ZL3b.json | yes |
| real_6_IT2a.json | yes |
| real_6_ZL3b.json | yes |
| score_tables.md | yes |
| t720.svg | NO |
| verdict.json | yes |

New files with no original: logs/ctrl10.log, logs/graph.log, logs/report_gate.log, logs/report_score.log

## ORDER.md final hashes against the replay

| File | Match |
|---|---|
| plan.md | yes |
| verdict.json | yes |
| score_tables.md | yes |
| diag6_0_5.json | yes |
| diag6_10_15.json | yes |
| diag6_5_10.json | yes |
| ctrl10.json | yes |
| t720.svg | NO (ORDER.md length 64) |
| ../../scripts/t720_ctrl10.py | yes |
| ../../scripts/t720_diag6.py | yes |
| ../../scripts/t720_gate.py | yes |
| ../../scripts/t720_graph.py | yes |
| ../../scripts/t720_lib.py | yes |
| ../../scripts/t720_real.py | yes |
| ../../scripts/t720_report.py | yes |

## Numbers no script writes, recomputed from the replay

| Quantity | Replayed |
|---|---|
| calib6 real peak, z0 | 0.0529, 7.12 |
| calib6 base, halfway, frac, added | +0.0097, +0.0313, 0.0065, +0.0278 |
| calib6 planted, rel. error | +0.0367, 17.3% |
| calib6 planted each | +0.022, +0.051, +0.052, +0.006, +0.047, +0.041 |
| diag base mean (SD), n | +0.0061 (0.0217), 15 |
| diag planted mean (SD) | +0.0357 (0.0210) |
| diag paired mean (SD) | +0.0296 (0.0050) |
| diag halfway, rel. error | +0.0295, 20.9% |
| base SE, paired SE, SE for 6 bases | 0.0056, 0.0013, 0.0088 |
| paired over .02645; .0296 over .0265 | 11.8%; 11.7% |
| calib10 A real, base, SD, halfway, q, planted | 0.7768, 0.2633, 0.0014, 0.5200, 0.7050, 0.5200 |
| calib10 B real, base, SD, halfway, q, planted | 0.8099, 0.2385, 0.0007, 0.5242, 0.7016, 0.5242 |
| half plant lift A, B | +0.257, +0.286 |
| Bible real, bar | Latin 0.337 0.213; Italian 0.388 0.240; German 0.356 0.256; English 0.452 0.281; French 0.391 0.269; Spanish 0.359 0.259 |
| item 10 gate: cells with 20 of 20 | 12 of 12 |

## Design check table (plan.md), recomputed from results/t692/gate

| Reading | Hand | Peak bar | Half (peak) | z0 bar | Half (z0) | Full (peak) | Full (z0) | plan.md equal |
|---|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b | 1 | .076 | 6 | 1.59 | 7 | 11 | 16 | yes |
| ZL3b | 2 | .026 | 10 | 0.93 | 9 | 14 | 18 | yes |
| ZL3b | 3 | .027 | 7 | 1.10 | 8 | 17 | 18 | yes |
| ZL3b | 5 | .271 | 1 | 1.43 | 1 | - | - | yes |
| ZL3b | A-1 | .078 | 6 | 1.31 | 2 | - | - | yes |
| IT2a | 1 | .046 | 5 | 1.25 | 10 | 13 | 15 | yes |
| IT2a | 2 | .038 | 6 | 0.62 | 13 | 16 | 20 | yes |
| IT2a | 3 | .037 | 7 | 1.54 | 6 | 15 | 18 | yes |
| IT2a | 5 | .263 | 3 | 1.55 | 3 | - | - | yes |
| IT2a | A-1 | .200 | 3 | 1.96 | 3 | - | - | yes |

SD of unplanted peaks, hands 1-3: ZL3b 1 0.054, ZL3b 2 0.031, ZL3b 3 0.030, IT2a 1 0.030, IT2a 2 0.030, IT2a 3 0.031
