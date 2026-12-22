# T970: replay of T535

**supported.** T535's committed scripts, rerun unchanged on their own seeds, reproduce every number in
`results/t535/t535.md` and every T535 number in F606. The texts are byte-identical.

The whole of T535 was replayed, as set in `plan.md`. It took 8 minutes on the coordinator Mac.

## Commands

From the worktree root; OUT is a scratch folder outside `results/`.

| Command | Exit |
|---|---:|
| `sh scripts/t970_run.sh OUT` | 0 |
| its step `t535_combined_edge.py`, through `scripts/t970_one_worker.py` | 0 |
| its step `t535_report.py` | 0 |
| `nice -n 10 python3 -P -s -B scripts/t970_compare.py OUT/t535` | 0 |

Python 3.14.5, no third-party packages, `PYTHONHASHSEED=0`. The only departure is the pool cut from two
workers to one. No old script was changed or patched. `results/t535/` was not written.

## Files

| Compared | Result |
|---|---|
| Verdict texts and layouts, 10 + 10 files | 20 of 20 byte-identical |
| Ablation texts and layouts (commit 5926a63), 9 + 9 files | 18 of 18 byte-identical |
| `controls.md`, `t535.md`, `t535.svg` | byte-identical |
| `t535.json` | 718 of 718 values equal; entries in another order |
| `run.log` | same lines in another order |
| Numbers in `t535.md`, outside the hand-written Reading section | 674 of 674 equal (`numbers.csv`) |

The order differs because one worker finishes jobs in job order and two do not.

`replay/` holds the replayed outputs. `texts.sha256` holds the hashes of the replayed texts.

## F606 and the decisive numbers

B / A where two values are given. Medians of seeds 610-614.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Traits missed by seed, B | 4,2,1,1,1 | 4,2,1,1,1 | yes |
| Traits missed by seed, A | 3,2,1,2,2 | 3,2,1,2,2 | yes |
| Median traits missed | 1 / 2 | 1 / 2 | yes |
| Verdict | favored | favored | yes |
| Edge MI excess | +.244 / +.125 | +.244 / +.125 | yes |
| Edge MI excess, Voynich | +.250 / +.138 | +.250 / +.138 | yes |
| Edge MI excess, T531 (read from `t531.json`, not rerun) | +.164 / +.087 | +.164 / +.087 | yes |
| Drift rho | +.291 / +.230 | +.291 / +.230 | yes |
| Near-repeat excess | +27.2 / +37.3% | +27.2 / +37.3% | yes |
| Near-repeat excess, Voynich | +29.4 / +24.9% | +29.4 / +24.9% | yes |
| Lowest reader recovery | 99.26% | 99.26% | yes |
| Types per 10k, B (Voynich) | 3,038 (2,307) | 3,038 (2,307) | yes |
| B seeds missing types | 5/5 | 5/5 | yes |
| Split share | 26.3 / 16.2% | 26.3 / 16.2% | yes |
| Split share, Voynich | 41.2 / 33.2% | 41.2 / 33.2% | yes |
| Ablation median misses: full, h 0, r 0, f 0 | 2, 3, 3, 2 | 2, 3, 3, 2 | yes |
| Types per 10k at f 0 | 2,344 | 2,344 | yes |
| Edge-keeping off against T531 B seed 580 | byte-identical | byte-identical | yes |

The Reading section of `t535.md` is typed into `t535_report.py`, so a rerun cannot test it. Its counts and
values were checked against the replayed `t535.json` and hold.

## Wording that does not quite fit the data

None of these changes a number or the verdict.

- F606 names only word-pair MI and near-repeats for h 0. That arm also misses halves on 2 of 3 seeds
  (B 610 and 611), which is what makes its median 3.
- The Reading section says edge MI and R miss 1 of "20 section and seed cells". There are 10 section and seed
  cells; 20 counts both traits.
- F606 says "reader >= 99.26%". The lowest recovery is 99.257%, which rounds to 99.26%.
