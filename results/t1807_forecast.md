# T1807 forecast: blind solves of the tune cipher under the length-fair objectives

Development cipher T580 B seed 900 only; T844's frozen search; `solver_obj`. Plan and controls: `results/t1807/plan.md`, `results/t1807/README.md`.

## Every solve

Accuracy: letters right over all true letters; a letter counts only where its word's split is the true one. Gap: found objective less the truth-pinned state's under the same option, in nats; positive means the found state ranks higher.

| objective | seed | letter accuracy | split match | objective | truth-pinned objective | gap | truth-pinned accuracy | permuted-key mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| current | 0 | 0.112 | 0.683 | -248,047 | -249,428 | +1,381 | 0.806 | 0.047 |
| current | 1 | 0.106 | 0.690 | -248,733 | -248,794 | +61 | 0.820 | 0.048 |
| current | 2 | 0.102 | 0.710 | -246,766 | -244,358 | -2,407 | 0.841 | 0.049 |
| llr | 0 | 0.852 | 0.912 | -160,560 | -170,544 | +9,984 | 0.806 | 0.051 |
| llr | 1 | 0.852 | 0.911 | -160,766 | -169,655 | +8,889 | 0.820 | 0.053 |
| llr | 2 | 0.876 | 0.927 | -156,276 | -165,411 | +9,135 | 0.841 | 0.053 |
| chan | 0 | 0.851 | 0.912 | -151,976 | -162,592 | +10,616 | 0.806 | 0.051 |
| chan | 1 | 0.854 | 0.911 | -152,401 | -162,026 | +9,625 | 0.820 | 0.053 |
| chan | 2 | 0.875 | 0.927 | -146,934 | -156,871 | +9,937 | 0.841 | 0.052 |

## Gate dry run

The decode task's gate is a median found state at 0.30 of letters or more. Seeds 0, 1 and 2.

| objective | accuracies | median | gate | solves at .30 or more |
|---|---|---:|---|---:|
| current | 0.112, 0.106, 0.102 | 0.106 | fails | 0 of 3 |
| llr | 0.852, 0.852, 0.876 | 0.852 | passes | 3 of 3 |
| chan | 0.851, 0.854, 0.875 | 0.854 | passes | 3 of 3 |

Forecast: the gate passes under llr and chan on this cipher.

## Strongest competitor

`current` at the same search: 0.112, 0.106, 0.102, median 0.106, range 0.010. It prefers its found state to the truth-pinned one in 2 of 3 seeds.

## Weakest effect

A gain is a median less `current`'s median. Three seeds separate it when the objective's lowest seed is above `current`'s highest (1 in 20 by ranks if there is no difference). The smallest such gain, with the spreads seen, is (max - median) of `current` plus (median - min) of the objective.

| objective | median gain over current | smallest separable gain | separated | gap positive (found above truth-pinned) |
|---|---:|---:|---|---:|
| llr | +0.747 | 0.006 | yes | 3 of 3 |
| chan | +0.748 | 0.009 | yes | 3 of 3 |

## True splits, seed 0

The same search with every word's split fixed to the cipher's own, so only the key is searched.

| objective | letter accuracy |
|---|---:|
| current | 0.990 |
| llr | 0.991 |
| chan | 0.991 |

![Letter accuracy per solve](t1807/t1807.svg)
