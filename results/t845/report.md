# T845: alternating exact split sweeps and key annealing

Issue #448. Project-generated ciphers only; no Voynich text was solved. Accuracy is T587 `acc_all`; each cell uses the median of solver seeds 0, 1, 2.

## Verdict

**REFUTED**. The predeclared rule was applied without changing it.

| Cell | Selected arm | Median accuracy |
|---|---|---:|
| Tune: T580 B seed 900, Genesis Latin | E8 | 0.126 |
| T535 B seed 610 | E8 | 0.072 |
| T580 Pliny B | E8 | 0.073 |

Supported requires all three medians >= .60. Refuted requires both held-out medians < .30; anything else is undecided.

## Reproduction gate

The gate passed before the search change: blind accuracies rounded to .107, .116 and .137; pinned objective gains were 869.575, 1,660.409 and 3,712.437 nats. The maximum letter-model score recomputation difference was 3.61e-11.

## Controls and freeze

| Control | Result |
|---|---|
| positive-rate stdout is byte-identical | pass |
| synthetic exact sweep reaches brute-force global optimum | pass |
| synthetic work cap and accounting | pass |

Frozen arm: `E8` (8,192 key proposals between exact sweeps). Binary sha256: `9853d0120a5c8c18c7329cacb74b16d118ff37143acfe9e0a3cd2789ec65d7f4`. The source-file hashes are in `freeze.json`; held-out runs verified them before starting.

A preliminary E8 launcher used the wrong Bible directory and stopped before solving. It produced no measurement; its log is preserved as `e8_technical_failure.log`.

## Every solve

Found - pinned J is the blind total objective minus the post-run truth-pinned total objective. Negative values mean the pinned state is better. Candidate coverage is the share of word tokens whose true split occurs anywhere in the lattice; it was computed after the blind solve and never fed to the method.

| Cell | Arm | Seed | Accuracy | Split start -> end | Candidate coverage | Pinned acc. | Found - pinned J | Key proposals | Split evals | Sweeps/restart | Work x baseline | Seconds |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pliny | E8 | 0 | 0.073 | 0.725 -> 0.715 | 0.934 | 0.641 | 9582.294 | 128,000,000 | 22,861,824 | 122 | 1.179 | 3454.6 |
| pliny | E8 | 1 | 0.083 | 0.705 -> 0.695 | 0.916 | 0.609 | 8765.288 | 128,000,000 | 26,188,032 | 122 | 1.205 | 2906.0 |
| pliny | E8 | 2 | 0.068 | 0.717 -> 0.704 | 0.928 | 0.640 | 7495.041 | 128,000,000 | 24,517,120 | 122 | 1.192 | 2959.8 |
| t535 | E8 | 0 | 0.048 | 0.724 -> 0.711 | 0.890 | 0.772 | -10955.824 | 128,000,000 | 34,370,816 | 122 | 1.269 | 3900.4 |
| t535 | E8 | 1 | 0.090 | 0.712 -> 0.698 | 0.881 | 0.759 | -8937.063 | 128,000,000 | 34,074,112 | 122 | 1.266 | 3839.5 |
| t535 | E8 | 2 | 0.072 | 0.707 -> 0.695 | 0.872 | 0.743 | -8307.886 | 128,000,000 | 33,605,632 | 122 | 1.263 | 3558.1 |
| tune | E2 | 0 | 0.131 | 0.690 -> 0.681 | 0.920 | 0.806 | -967.999 | 128,000,000 | 102,565,888 | 488 | 1.801 | 4338.0 |
| tune | E2 | 1 | 0.106 | 0.695 -> 0.688 | 0.918 | 0.799 | -2743.172 | 128,000,000 | 115,933,184 | 488 | 1.906 | 4312.4 |
| tune | E2 | 2 | 0.109 | 0.715 -> 0.709 | 0.932 | 0.839 | -4697.853 | 128,000,000 | 86,325,248 | 488 | 1.674 | 3792.7 |
| tune | E8 | 0 | 0.126 | 0.690 -> 0.682 | 0.920 | 0.806 | -515.960 | 128,000,000 | 25,641,472 | 122 | 1.200 | 4183.9 |
| tune | E8 | 1 | 0.146 | 0.695 -> 0.690 | 0.918 | 0.799 | -2399.565 | 128,000,000 | 28,983,296 | 122 | 1.226 | 4134.2 |
| tune | E8 | 2 | 0.109 | 0.715 -> 0.709 | 0.932 | 0.839 | -3917.761 | 128,000,000 | 21,581,312 | 122 | 1.169 | 2708.9 |

## Tuning sequence

Tuning used only T580 B seed 900, Genesis Latin. E8 ran first and missed .60; E2 then ran and also missed it. E8 was frozen because its median accuracy .126 exceeded E2's .109. No further variants were added.

Each blind solve used 128 restarts x 1,000,000 key proposals. The cap was 512,000,000 work units. The separate pinned diagnostic used four restarts and the unchanged random-split mode. Raw per-seed measurements are in `runs.jsonl`.

## Interpretation

Exact sweeps improve the objective conditional on the current key and other splits, but they do not globally optimize the joint state. On the tune cell, E8's .126 median was only slightly above T618's .116 baseline, and E2 was worse at .109. Split match stayed near its starting value while candidate coverage was .872–.934 across all runs.

On Pliny, the blind states scored 7,495–9,582 nats above their truth-pinned states while reading only .068–.083. A higher objective is therefore not evidence of a reading on that cell. Search and objective behavior must be interpreted separately; neither supports the proposed method here.

