# T1263 comparison with T679

Checks: 158; passing: 156; failing: 2

## exact checks: 120 of 120 pass

| Reading | Item | Published | Mine | Result | Note |
| --- | --- | --- | --- | --- | --- |
| ZL3b | later edges | 624 | 624 | pass |  |
| ZL3b | distinct word pairs | 594 | 594 | pass |  |
| ZL3b | raw top-ten | 26.0000 | 26 | pass |  |
| ZL3b | raw share (6 dec) | 0.041667 | 0.041667 | pass |  |
| ZL3b | positive types | 591 | 591 | pass |  |
| ZL3b | excess top-ten (4 dec) | 20.3812 | 20.3812 | pass |  |
| ZL3b | excess total (4 dec) | 569.2515 | 569.2515 | pass |  |
| ZL3b | excess share (6 dec) | 0.035804 | 0.035804 | pass |  |
| ZL3b | plant edges | 374 | 374 | pass |  |
| ZL3b | single-plant target | 125 | 125 | pass |  |
| ZL3b | largest class capacity | 124 | 124 | pass |  |
| ZL3b | single plant feasibility | infeasible | infeasible | pass |  |
| IT2a | later edges | 626 | 626 | pass |  |
| IT2a | distinct word pairs | 599 | 599 | pass |  |
| IT2a | raw top-ten | 25.0000 | 25 | pass |  |
| IT2a | raw share (6 dec) | 0.039936 | 0.039936 | pass |  |
| IT2a | positive types | 596 | 596 | pass |  |
| IT2a | excess top-ten (4 dec) | 19.8392 | 19.8392 | pass |  |
| IT2a | excess total (4 dec) | 573.3303 | 573.3303 | pass |  |
| IT2a | excess share (6 dec) | 0.034604 | 0.034604 | pass |  |
| IT2a | plant edges | 376 | 376 | pass |  |
| IT2a | single-plant target | 125 | 125 | pass |  |
| IT2a | largest class capacity | 129 | 129 | pass |  |
| IT2a | single plant feasibility | feasible | feasible | pass |  |
| GC2a | later edges | 601 | 601 | pass |  |
| GC2a | distinct word pairs | 567 | 567 | pass |  |
| GC2a | raw top-ten | 30.0000 | 30 | pass |  |
| GC2a | raw share (6 dec) | 0.049917 | 0.049917 | pass |  |
| GC2a | positive types | 565 | 565 | pass |  |
| GC2a | excess top-ten (4 dec) | 24.3688 | 24.3688 | pass |  |
| GC2a | excess total (4 dec) | 545.1047 | 545.1047 | pass |  |
| GC2a | excess share (6 dec) | 0.044705 | 0.044705 | pass |  |
| GC2a | plant edges | 361 | 361 | pass |  |
| GC2a | single-plant target | 120 | 120 | pass |  |
| GC2a | largest class capacity | 121 | 121 | pass |  |
| GC2a | single plant feasibility | feasible | feasible | pass |  |

## draw checks: 36 of 38 pass

| Reading | Item | Published | Mine | Result | Note |
| --- | --- | --- | --- | --- | --- |
| ZL3b | clean formula calls (<=1 of 20) | 0 | 0 | pass |  |
| ZL3b | plant formula calls (>=18 of 20) | 20 | 20 | pass |  |
| ZL3b | Raw upper-tail p (3 SE = 0.014600) | 0.364864 | 0.385261 | FAIL | difference 0.020397 = 4.19 SE |
| ZL3b | Raw P2.5 in my rank band [0.033654, 0.033654] | 0.033654 | 0.033654 | pass |  |
| ZL3b | Raw P97.5 in my rank band [0.048077, 0.049679] | 0.048077 | 0.049679 | pass |  |
| ZL3b | Raw P99 in my rank band [0.049679, 0.051282] | 0.049679 | 0.051282 | pass |  |
| ZL3b | Excess upper-tail p (3 SE = 0.013410) | 0.260074 | 0.275972 | FAIL | difference 0.015898 = 3.56 SE |
| ZL3b | Excess P2.5 in my rank band [0.028318, 0.028978] | 0.028859 | 0.028696 | pass |  |
| ZL3b | Excess P97.5 in my rank band [0.040007, 0.040671] | 0.040293 | 0.040270 | pass |  |
| ZL3b | Excess P99 in my rank band [0.041408, 0.042145] | 0.041707 | 0.041651 | pass |  |
| ZL3b | raw verdict | spread | spread | pass |  |
| ZL3b | excess verdict | spread | spread | pass |  |
| IT2a | clean formula calls (<=1 of 20) | 0 | 0 | pass |  |
| IT2a | plant formula calls (>=18 of 20) | 20 | 20 | pass |  |
| IT2a | single plant formula calls (0) | 0/20 | 0 | pass |  |
| IT2a | Raw upper-tail p (3 SE = 0.014236) | 0.341066 | 0.342466 | pass | difference 0.001400 = 0.29 SE |
| IT2a | Raw P2.5 in my rank band [0.031949, 0.031949] | 0.031949 | 0.031949 | pass |  |
| IT2a | Raw P97.5 in my rank band [0.044728, 0.046326] | 0.044728 | 0.046326 | pass |  |
| IT2a | Raw P99 in my rank band [0.046326, 0.047923] | 0.047923 | 0.047923 | pass |  |
| IT2a | Excess upper-tail p (3 SE = 0.013750) | 0.290971 | 0.300170 | pass | difference 0.009199 = 2.01 SE |
| IT2a | Excess P2.5 in my rank band [0.027539, 0.028049] | 0.027824 | 0.027756 | pass |  |
| IT2a | Excess P97.5 in my rank band [0.038742, 0.039314] | 0.038981 | 0.038986 | pass |  |
| IT2a | Excess P99 in my rank band [0.039960, 0.040881] | 0.040314 | 0.040411 | pass |  |
| IT2a | raw verdict | spread | spread | pass |  |
| IT2a | excess verdict | spread | spread | pass |  |
| GC2a | clean formula calls (<=1 of 20) | 0 | 0 | pass |  |
| GC2a | plant formula calls (>=18 of 20) | 20 | 20 | pass |  |
| GC2a | single plant formula calls (0) | 0/20 | 0 | pass |  |
| GC2a | Raw upper-tail p (3 SE = 0.005452) | 0.030997 | 0.034197 | pass | difference 0.003200 = 1.76 SE |
| GC2a | Raw P2.5 in my rank band [0.034942, 0.034942] | 0.034942 | 0.034942 | pass |  |
| GC2a | Raw P97.5 in my rank band [0.049917, 0.049917] | 0.049917 | 0.049917 | pass |  |
| GC2a | Raw P99 in my rank band [0.051581, 0.053245] | 0.051581 | 0.051581 | pass |  |
| GC2a | Excess upper-tail p (3 SE = 0.002158) | 0.003900 | 0.005199 | pass | difference 0.001299 = 1.81 SE |
| GC2a | Excess P2.5 in my rank band [0.030211, 0.030717] | 0.030478 | 0.030461 | pass |  |
| GC2a | Excess P97.5 in my rank band [0.041643, 0.042267] | 0.041895 | 0.041931 | pass |  |
| GC2a | Excess P99 in my rank band [0.043001, 0.044078] | 0.043259 | 0.043494 | pass |  |
| GC2a | raw verdict | spread | spread | pass |  |
| GC2a | excess verdict | spread | spread | pass |  |

