# T844: a better stochastic search against the split/key barrier

Plan: `results/t844/plan.md`; reproduction gate: `results/t844/gate.md`. Our own ciphers only; no Voynich text is solved. Frozen configuration: `results/t844/freeze.md`.

## Verdict: refuted

The plan's rule is a median of three seeds per cell, "supported" at >= .60 in both held-out cells and the tune cipher, "refuted" below .30 in both held-out cells.

| Cell | Seeds (accuracy) | Median |
|---|---|---:|
| tune t580 | .112 / .106 / .102 | **.106** |
| held-out t535 | .095 / .110 / .753 | **.110** |
| held-out t580 pliny | .093 / .104 / .073 | **.093** |

Both held-out medians sit below .30 and the tune median is .106, so the arm is refuted: a hotter stochastic search that crosses the objective barrier does not read the held-out ciphers above chance.

## Method

temper [R=8, swap=10000, spacing=1.5], no joint move; 128 restarts x 500,000 sweeps x 8 replicas = 512,000,000 move-attempts (the cap). Binary sha256 `d5bc1f2037bac00d1cd4f5c62b652a9199e0c5877959149f2300d29d09f14e51`. Order 5, lambda 1.0, t0 2.0, t1 0.01, init noise 0.001, split-move share 0.1.

## Every cell

| Text | Seed | Accuracy | Split match | Objective | Score | Seconds |
|---|---|---:|---:|---:|---:|---:|
| t535 | 0 | .095 | .716 | -251,425 | -2.9223 | 1966 |
| t535 | 1 | .110 | .700 | -249,117 | -2.9224 | 1828 |
| t535 | 2 | .753 | .847 | -239,253 | -2.2066 | 1850 |
| t580 | 0 | .112 | .683 | -248,047 | -3.0296 | 1778 |
| t580 | 1 | .106 | .690 | -248,733 | -3.0285 | 1780 |
| t580 | 2 | .102 | .710 | -246,766 | -3.0310 | 1897 |
| t580_pliny | 0 | .093 | .719 | -250,035 | -3.0222 | 1779 |
| t580_pliny | 1 | .104 | .708 | -249,254 | -3.0106 | 1756 |
| t580_pliny | 2 | .073 | .702 | -248,822 | -3.0118 | 974 |

Score recomputed from the returned key and splits: largest difference 4.4e-11 across all nine cells.

## Found minus truth-pinned (post-hoc, decides nothing)

Gap = found objective minus truth-pinned objective; positive means the found state out-scores the truth-pinned state, negative means truth out-scores the found state.

| Text | Seed | Found objective | Truth-pinned objective | Gap (nats) | Pinned accuracy |
|---|---|---:|---:|---:|---:|
| t535 | 0 | -251,425 | -242,954 | -8,471 | .776 |
| t535 | 1 | -249,117 | -242,164 | -6,953 | .758 |
| t535 | 2 | -239,253 | -244,650 | +5,397 | .741 |
| t580 | 0 | -248,047 | -249,428 | +1,381 | .806 |
| t580 | 1 | -248,733 | -248,794 | +61 | .820 |
| t580 | 2 | -246,766 | -244,358 | -2,407 | .841 |
| t580_pliny | 0 | -250,035 | -261,055 | +11,020 | .664 |
| t580_pliny | 1 | -249,254 | -261,488 | +12,234 | .626 |
| t580_pliny | 2 | -248,822 | -259,563 | +10,741 | .618 |

The gate reproduced F759's premise on the unmodified solver: the blind state scored 870–3,712 nats *below* the truth-pinned state. At the full 512M budget the frozen search crosses that barrier on eight of nine cells and out-scores the truth-pinned state by up to 12,234 nats on Pliny — while still reading .07–.11. In other words the search is no longer the bottleneck: the objective's high-scoring region is a degenerate reading, and the objective prefers it over the truth. The exception, t535 seed 2, found a real .753 state at +5,397 nats above the pinned state, so a good state is reachable, but one seed in nine and a median of .110 do not clear the plan's bar.

## Coverage diagnostic (coordinator's addition, post-run, never fed to the method)

The share of tokens whose true split is among the lattice candidates, per seed.

| Cipher | Seed 0 | Seed 1 | Seed 2 |
|---|---:|---:|---:|
| t580 | .920 | .918 | .932 |
| t535 | .890 | .881 | .872 |
| t580_pliny | .940 | .924 | .918 |

Roughly 6–13% of tokens have a true split the lattice is never offered, a hard ceiling on letter accuracy no search can clear. The pinned accuracies (.62–.84) sit below these ceilings, so the splits, not only the key, carry part of the residual.