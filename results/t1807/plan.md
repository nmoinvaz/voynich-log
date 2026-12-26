# T1807 plan: blind solves of the tune cipher under the length-fair objectives

Issue #1415. A build task that writes a forecast: no verdict. It reads only our own tune cipher. No held-out
cipher and no Voynich text is loaded, solved or scored.

## Cell, loader and build

- Cipher: T580 B seed 900 (`t580`), read by `t844_run.prepare` from `results/t587/t580_B_units.jsonl`
  (`t580_B_gen.json` is its generation record). No IVTFF file and no page list.
- Solver seeds 0, 1 and 2. A seed sets both the mdl segmentation (`587-t580-seg-mdl-K`) and the search
  (`587-t580-mdl-K`), as in T844.
- Order-5 Latin letter model, lattice of all splits, split-move share 0.1, lambda 1.0, t0 2.0, t1 0.01,
  init noise 0.001. `temper 8 10000 1.5`, 500,000 moves x 128 restarts.
- `solver_obj/` as on main (F1884), built here with `CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release`.
  Input is built by `scripts/t1800_run.py` (`with_tail`, `body`, `run`).
- `REPO` `~/Source/voynich-research`, bibles `~/Source/voynich-log/dl/bible`, `DL` `~/Source/voynich-log/dl`.
- At most 4 solves at once, `nice -n 10`.

## Solves

| Set | Splits | Objective | Seeds | Solves |
|---|---|---|---|---:|
| blind | chosen by the search | current, llr, chan | 0, 1, 2 | 9 |
| true splits | the cipher's own, fixed | current, llr, chan | 0 | 3 |

`both` is excluded by F1884's speed check.

For each blind solve: letter accuracy and word-split match (`P.score`'s `acc_all` and `split_all`), the
reported objective, and the truth-pinned state's objective under the same option.

The truth-pinned objective is `objective_forecast.terms` on the committed
`results/objective_forecast/states/t580_K_pinned.json`. Those states were searched under `current` with the
true letters pinned; under `llr` and `chan` they are only rescored. A truth-pinned value under `llr` or `chan`
is therefore a floor for what a pinned search under that option would reach.

## Controls

Positive control, run first and committed before the other 8 blind solves:

| Check | Bar |
|---|---|
| P0. `terms` on the 4 committed states against their stored objective | relative difference at most 1e-6 |
| P1. blind `current` seed 0 against `results/objective_forecast/states/t580_0_found.json` | same key and same split choice |
| P1b. the same solve against T844's cell (`results/t844/final/cells.jsonl`, t580 seed 0) | accuracy and split match equal; objective within 1e-9 relative |
| P2. true splits, `current`, seed 0 | accuracy at least .90 |

P1 shows this harness and binary run T844's search. P2 shows the search reads the cipher once the splits are
right. T844's gate read .990 there at 1,000,000 moves without tempering; the bar is set well under it because
the budget differs. If any of P0 to P2 fails, the result is control-failed and the other blind solves are not run.

The true-split solves under `llr` and `chan` run with P2 and are reported, not gating. A low value there is a
result about that objective, not about the harness.

Negative control, after the solves: for each of the 9 blind states, permute the solved letters among the unit
ids 1,000 times (`Random("t1807-null-NAME-K")`), keep the splits, and score. Bar: every state's null mean is
under .15, half the decode gate, so the gate cannot be passed without a key. If it fails, control-failed.

## What the forecast states

`results/t1807_forecast.md`, with all 3 seeds shown per objective:

- **Gate dry run.** Per objective, the median accuracy of the 3 found states against the decode task's gate of
  .30. It passes at .30 or more.
- **Strongest competitor.** `current` at the same search: its three accuracies, median and range.
- **Weakest effect.** For `llr` and `chan`, the gain is its median less `current`'s median. Three seeds
  separate a gain when the objective's lowest seed is above `current`'s highest (1 in 20 by ranks if there is
  no difference). The smallest median gain that would do so with the spreads seen is
  `(max - median)` of `current` plus `(median - min)` of the objective. Both numbers are given per objective.

Also given: found minus truth-pinned objective per solve. A positive value means the search found a state the
objective ranks above the truth-pinned one.

## Choices where the rule leaves a step open

- "The median found state reads at least .30" is read per objective, over its 3 seeds.
- "Separates from seed spread" is the no-overlap rule above.
- The positive and negative controls and their bars are this plan's; the issue names none.

## Stops

- The solver exits non-zero.
- A blind solve's reported objective differs from `terms` on its returned state by more than 1e-6 relative.
- A repeated solve is not byte-identical.

Each is reported as a bug and the run stops.

## Repeats and order

- All 12 solves run twice. Stdout bytes and each state file must match.
- The solver inputs of all 12 are hashed (without the letter model's temporary path) under `PYTHONHASHSEED`
  0 to 4. If the five sets agree, no value depends on set order, and the solves run under seed 0.
- Seeds 1 and 2 of `current` also have T844 cells. Agreement with them is reported, not gating.

No bar changes after a value is seen.
