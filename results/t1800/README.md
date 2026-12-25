# T1800: length-fair objective options in the solver

**The build is not usable under the plan's rule: check 3 (speed) failed.** Checks 1 and 2 passed. `objective both` takes +20.9% (plain) and +22.3% (joint) more time per move than `solver_t844`, past the 0.85 speed bar. No manuscript was decoded.

| check | bar | result | verdict |
|---|---|---|---|
| 1. byte identity | all 7 stdout comparisons identical | 7 of 7 | passed |
| 2. reported objective | all 12 within 1e-6, relative | 12 of 12, largest 2.1e-14 | passed |
| 3. speed | 15 median ratios in [0.85, 1.15], A/A in [0.95, 1.05] | 13 of 15; A/A 1.011, 0.997, 1.039 | **failed** |

## Using the build

`solver_obj/` is `solver_t844` at d181dba7 plus one tail option, `objective current|llr|chan|both`, on lattice solves. `scripts/t1800_run.py` gives `with_tail(of, cands, joint, temper, objective)` and a `run` that returns stdout and the reported value. The value goes to stderr, which `t347`'s `solve` discards.

## Check 1: byte identity

4 restarts x 20,000 moves. `plain`, `temper` and `joint`, each with no option and with `objective current`, plus the stream without a lattice. All 7 match `solver_t844`. The solver input was identical under `PYTHONHASHSEED` 0 to 4, so every later run used seed 0.

## Check 2: reported objective

4 restarts x 200,000 moves. The reported value against `objective_forecast.terms` on the returned key and choice.

| config | name | reported | relative difference | word types split (of 3672) | LM per window |
|---|---|---:|---:|---:|---:|
| plain | current | -252357.0797 | 2.2e-15 | 124 | -3.2075 |
| plain | llr | -194669.1353 | 4.9e-15 | 144 | -3.4002 |
| plain | chan | -188048.6342 | 3.9e-15 | 128 | -3.5693 |
| plain | both | -123537.4608 | 2.1e-14 | 272 | -3.6487 |
| temper | current | -251163.8534 | 1.3e-15 | 110 | -3.1129 |
| temper | llr | -189631.9616 | 4.6e-15 | 139 | -3.2069 |
| temper | chan | -156845.9117 | 3.0e-15 | 339 | -2.3738 |
| temper | both | -70901.0397 | 2.3e-15 | 360 | -2.2923 |
| joint | current | -249925.2379 | 7.1e-15 | 127 | -3.0938 |
| joint | llr | -189642.3976 | 8.4e-15 | 141 | -3.2507 |
| joint | chan | -152786.6427 | 2.1e-14 | 346 | -2.2612 |
| joint | both | -70414.5297 | 1.9e-14 | 350 | -2.2680 |

Reported, not deciding: the LM per window agrees with `terms` to the printed decimals. The nearest other term is at least 1.4% from each reported value, so the check can tell the four apart. Under `temper` and `joint`, `chan` and `both` split 339 to 360 word types, against 110 to 141 for `current` and `llr`.

## Check 3: speed

![Time per move against solver_t844](check3.svg)

5 rounds. The speed ratio is moves per CPU second over that of the round's two `solver_t844` runs, startup subtracted. It decides. The time change is the same number as time per move.

| config | variant | time per move | speed ratio | rounds, lowest to highest | with startup | wall | verdict |
|---|---|---:|---:|---|---:|---:|---|
| plain | no option | +0.6% | 0.994 | 0.951 to 1.010 | 0.993 | 0.977 | passed |
| plain | current | +0.2% | 0.998 | 0.936 to 1.022 | 0.997 | 0.987 | passed |
| plain | llr | +5.0% | 0.953 | 0.915 to 1.003 | 0.945 | 0.929 | passed |
| plain | chan | +11.9% | 0.893 | 0.859 to 0.921 | 0.894 | 0.892 | passed |
| plain | both | +20.9% | 0.827 | 0.808 to 0.861 | 0.822 | 0.845 | **failed** |
| temper | no option | +0.9% | 0.991 | 0.891 to 1.027 | 0.991 | 0.992 | passed |
| temper | current | -0.3% | 1.003 | 0.912 to 1.033 | 1.003 | 1.002 | passed |
| temper | llr | +5.0% | 0.952 | 0.878 to 0.968 | 0.952 | 0.917 | passed |
| temper | chan | +8.4% | 0.922 | 0.840 to 0.937 | 0.922 | 0.851 | passed |
| temper | both | +10.8% | 0.902 | 0.777 to 0.936 | 0.902 | 0.822 | passed |
| joint | no option | -2.9% | 1.030 | 0.972 to 1.100 | 1.030 | 1.059 | passed |
| joint | current | +0.1% | 0.999 | 0.969 to 1.031 | 0.999 | 1.017 | passed |
| joint | llr | +10.1% | 0.909 | 0.872 to 0.969 | 0.908 | 0.978 | passed |
| joint | chan | +7.6% | 0.929 | 0.815 to 1.025 | 0.929 | 0.899 | passed |
| joint | both | +22.3% | 0.818 | 0.761 to 0.857 | 0.818 | 0.825 | **failed** |

The A/A control (second `solver_t844` run over the first) was within bounds in all three configs, so the plan's one rerun did not apply. The machine carried other work: load 44 at the start and 59 at the end, on 18 CPUs.

Across the 210 timed solves, runs that should return the same bytes did, and the 200,000-move outputs of the four names match check 2's.

## What the plan got wrong

The speed bar times each name on its own search path. It therefore mixes what the objective code costs with what the visited states cost.

- **Under the plan's rule:** check 3 failed and the build is not usable.
- **As a statement about the code:** not settled. `llr` only changes the letter table's values and runs the same per-move code as `current`. It still took +5.0% to +10.1% more time, so the path alone moves the speed by that much. The added cost of `chan`'s terms was not measured separately.

With no option or `objective current`, time per move is within 3% of `solver_t844` in all six cells.

## Commands and exit codes

From the worktree root. `scripts/t1800_env.sh` holds the environment and arguments.

| command | exit codes |
|---|---|
| `bash scripts/t1800_check1.sh` | input hashes 0 (x5), check 1: 0 |
| `bash scripts/t1800_check2.sh` | check 2: 0, repeat of check 1: 0, repeat of check 2: 0 |
| `bash scripts/t1800_compare.sh` | 0 (25 files, 0 differ) |
| `bash scripts/t1800_check3.sh` | timing 0, bars 3 (a bar failed) |
| `python3.14 -B -s scripts/t1800_plot.py results/t1800/check3.json results/t1800/check3.log results/t1800/check3.svg` | 0 |

`check2.log` ends with two "differs" lines. They are a bug in my first comparison loop, whose file globs expanded in the wrong folder and named no file. `t1800_compare.sh` replaces it and compared the same outputs.
