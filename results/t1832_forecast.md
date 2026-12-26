# T1832 forecast: the annealer under `llr` on T1814's three Naibbe ciphers

`solver_obj` at T1807's frozen search and letter model, `llr`, blind, seeds 0, 1 and 2. Development ciphers only. Plan and controls: `results/t1832/plan.md`, `results/t1832/README.md`.

## Every solve

Letters: T587's count. Gap: found objective less the truth-pinned state's, in nats; positive means the found state ranks higher. The truth-pinned state is the true-splits solve. The lattice ceiling is the share of letters in words whose true split the blind search can choose.

| cipher | seed | letters | split match | lattice ceiling | objective | truth-pinned objective | gap | permuted-key mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) plain | 0 | 0.9850 | 0.9882 | 0.9894 | -184,830 | -182,056 | -2,774 | 0.0541 |
| (a) plain | 1 | 0.9769 | 0.9821 | 0.9815 | -185,090 | -182,056 | -3,034 | 0.0524 |
| (a) plain | 2 | 0.9758 | 0.9812 | 0.9802 | -185,631 | -182,056 | -3,575 | 0.0522 |
| (b) k/t merged | 0 | 0.9084 | 0.9773 | 0.9910 | -199,861 | -198,888 | -974 | 0.0544 |
| (b) k/t merged | 1 | 0.9084 | 0.9771 | 0.9909 | -199,741 | -198,888 | -853 | 0.0535 |
| (b) k/t merged | 2 | 0.8904 | 0.9631 | 0.9781 | -199,671 | -198,888 | -783 | 0.0542 |
| (c) four shared | 0 | 0.9348 | 0.9827 | 0.9861 | -193,459 | -190,736 | -2,723 | 0.0537 |
| (c) four shared | 1 | 0.9354 | 0.9822 | 0.9870 | -193,498 | -190,736 | -2,762 | 0.0522 |
| (c) four shared | 2 | 0.9333 | 0.9816 | 0.9850 | -193,070 | -190,736 | -2,334 | 0.0533 |

## Gate dry run

A cipher passes when the median found state reads at least 0.30 of letters.

| cipher | seed 0 | seed 1 | seed 2 | median | gate | seeds at .30 or more |
|---|---:|---:|---:|---:|---|---:|
| (a) plain | 0.9850 | 0.9769 | 0.9758 | 0.9769 | passes | 3 of 3 |
| (b) k/t merged | 0.9084 | 0.9084 | 0.8904 | 0.9084 | passes | 3 of 3 |
| (c) four shared | 0.9348 | 0.9354 | 0.9333 | 0.9348 | passes | 3 of 3 |

Forecast: the gate passes on 3 of 3 ciphers: (a) plain, (b) k/t merged, (c) four shared.

## Strongest competitor

The Gibbs decipherer's T1814 blind reads (highest joint of 48 restarts).

| cipher | Gibbs | annealer seeds | annealer median | median less Gibbs | annealer best |
|---|---:|---|---:|---:|---:|
| (a) plain | 0.9932 | 0.9850, 0.9769, 0.9758 | 0.9769 | -0.0163 | 0.9850 |
| (b) k/t merged | 0.8949 | 0.9084, 0.9084, 0.8904 | 0.9084 | +0.0135 | 0.9084 |
| (c) four shared | 0.9444 | 0.9348, 0.9354, 0.9333 | 0.9348 | -0.0096 | 0.9354 |

## Weakest effect

Chance, the share of the commonest true letter, is 0.1164. Three seeds separate a read from chance when the lowest seed is above it. The smallest median read that would do so with the spread seen is chance plus (median - min).

| cipher | annealer seeds | median | min | median less chance | smallest separable median read | separated |
|---|---|---:|---:|---:|---:|---|
| (a) plain | 0.9850, 0.9769, 0.9758 | 0.9769 | 0.9758 | +0.8604 | 0.1175 | yes |
| (b) k/t merged | 0.9084, 0.9084, 0.8904 | 0.9084 | 0.8904 | +0.7920 | 0.1345 | yes |
| (c) four shared | 0.9348, 0.9354, 0.9333 | 0.9348 | 0.9333 | +0.8183 | 0.1179 | yes |

## True splits, seed 0

Splits fixed to the cipher's own. The commonest-letter state gives each unit its commonest true letter, rescored without a search; it decides nothing.

| cipher | letters, searched | objective, searched | letters, commonest | objective, commonest |
|---|---:|---:|---:|---:|
| (a) plain | 0.9947 | -182,056 | 0.9986 | -182,324 |
| (b) k/t merged | 0.9299 | -198,888 | 0.9419 | -201,000 |
| (c) four shared | 0.9498 | -190,736 | 0.9571 | -191,782 |

## Merged or shared units

Letters recovered on the tokens of merged (b) or shared (c) units.

| cipher | tokens | seed 0 | seed 1 | seed 2 | true splits |
|---|---:|---:|---:|---:|---:|
| (b) k/t merged | 11,498 | 0.7854 | 0.7854 | 0.7805 | 0.7990 |
| (c) four shared | 3,082 | 0.4955 | 0.4945 | 0.4951 | 0.5068 |

![Letters recovered per cipher](t1832/t1832.svg)
