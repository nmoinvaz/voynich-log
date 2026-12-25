# T844 reproduction gate

Run before any new method, with the unmodified `solver/` binary (sha256 `d8fc1fab54e8bfd7429f541286727ac1ae4538044e3634479df275f75956154`) at origin/main. Plan: `results/t844/plan.md`. All cells are the tune cipher T580 B seed 900; no other cipher is touched here.

## Verdict: reproduced

| Step | Expected | Got | Match |
|---|---:|---:|:--:|
| Lattice baseline, T580 B arm L (3 seeds) | median ~.116 | .107 / .116 / .137, median **.116** | yes |
| Truth-pinned gap (F759), blind vs pinned objective | +870 / +1,660 / +3,712 nats | +870 / +1,660 / +3,712 | yes |
| Truth-pinned accuracy | .80-.84 | .806 / .799 / .839 | yes |

The blind state scores 870-3,712 nats below the pinned state, which reads ~.80-.84: the objective already prefers the right reading and the search does not reach it. This is the premise the two arms attack.

## Controls (all of `t618_solve.py`'s, all pass)

| Control | Result | Pass |
|---|---|:--:|
| byte-identical stdout, new option off vs main | sha256 `6060bf23` (1939 bytes) | yes |
| byte-identical stdout, one split per type vs main | sha256 `6060bf23` | yes |
| T587 mdl cell, T580 seed 0, through the lattice path | .1258 == stored .1258 | yes |
| score recomputed from key and splits, lattice at 4 restarts | -3.16932 == -3.16932 (101 types moved) | yes |
| lattice time over main's, same cell (stop above 10) | ratio 2.81 | yes |
| true splits through the lattice path, T580 seed 0 | .990 >= .98 | yes |

## Coverage diagnostic (coordinator's addition, post-run, never fed to the method)

The share of tokens whose true split is among the lattice candidates, per seed:

| Seed | Covered of 23,000 | Share |
|---:|---:|---:|
| 0 | 21,163 | .920 |
| 1 | 21,122 | .918 |
| 2 | 21,444 | .932 |

Median ~.920. About 8% of tokens have a true split the lattice is never offered, so even a perfect search cannot split them right and they contribute no positive letter-accuracy count. The reachable-split ceiling is ~.92, consistent with F759's pinned ceiling, and the pinned state's .80-.84 sits below it.