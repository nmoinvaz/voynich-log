# Objective dry run: which objective ranks the truth above T844's found state (exploratory)

Command, per state: `VOYNICH_ANNEAL=<solver_t844 build> VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001 python3.14 -B -s scripts/objective_forecast.py ~/Source/voynich-research dl/bible work dl results/objective_forecast/states state t580 SEED found|pinned`, then the same with `score`. All exit 0.

T844's frozen search (temper 8, 10000, 1.5; 500,000 moves x 128 restarts) on the T580 tune cipher only, seeds 0 to 2. `found` searches the splits blind; `pinned` fixes the true splits and searches the key. The found states reproduce T844's tune accuracies (.112, .106, .102; seed 0's objective -248,047.31197641272 as in T844). Each state is then scored, without searching again, under the current objective and four length-fair candidates (`terms()` in the script). `current` equals the solver's own reported objective for every state (asserted).

| cell | state | acc | units | current | llr | chan | both | per_letter |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| t580 0 | found | 0.112 | 28,026 | -248,047 | -186,999 | -185,403 | -124,355 | -3.0296 |
| t580 0 | pinned | 0.806 | 32,387 | -249,428 | -170,544 | -162,592 | -83,708 | -2.5517 |
| t580 1 | found | 0.106 | 28,136 | -248,733 | -187,190 | -185,618 | -124,074 | -3.0285 |
| t580 1 | pinned | 0.820 | 32,542 | -248,794 | -169,655 | -162,026 | -82,888 | -2.5003 |
| t580 2 | found | 0.102 | 28,145 | -246,766 | -185,883 | -183,650 | -122,767 | -3.0310 |
| t580 2 | pinned | 0.841 | 32,550 | -244,358 | -165,411 | -156,871 | -77,923 | -2.4222 |

| objective | truth-pinned minus found, per seed | pinned wins |
|---|---|---:|
| current | -1,381, -61, +2,407 | 1 of 3 |
| llr | +16,455, +17,534, +20,472 | 3 of 3 |
| chan | +22,811, +23,592, +26,779 | 3 of 3 |
| both | +40,646, +41,187, +44,844 | 3 of 3 |
| per_letter | +0.4779, +0.5282, +0.6089 | 3 of 3 |

## Reading

- Under the current objective the truth-pinned state wins only 1 of 3, as T844 found (F1881): the objective charges each emitted unit, and the found states emit about 4,400 fewer units.
- Every length-fair candidate ranks the truth-pinned state first on all 3 seeds, by wide margins.
- Ranking is not finding: these states were found under the current objective. Whether a blind search under llr or chan reaches truth-like states is T1807's question. The Gibbs decipherer, whose joint is normalized, already reads this cipher blind at .908 (F1889).

Exploratory: the candidates were written after T844's result, and nothing here is a verdict.
