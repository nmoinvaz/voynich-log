# T844 plan: a better stochastic search against the split/key barrier

Issue #447, branch `runs/i447-t844`, worktree `~/Source/voynich-log-wt/t844`. Runner macmini. This plan is fixed before any solve. Stage 1 only: our own ciphers. No Voynich text is solved in this task.

## Question

Does a better stochastic search let the Rust solver read our own ciphers with blind word splits? F759 (T618) shows the annealing search, not the objective, is the barrier: a state with true letters pinned reads .80-.84 and scores 870-3,712 nats higher than the blind state the anneal settles in. If a better search reaches that basin from nothing, median letter accuracy should cross the issue's .60 bar.

## Rule (the issue's, unchanged)

- supported if the median letter accuracy is >= .60 in both held-out cells and the tune cipher;
- refuted if below .30 in both held-out cells;
- else undecided.
- Also report, per cell, the found state's score minus the truth-pinned state's score.

Scoring is T587's: a letter counts only where its word's blind split equals the true split and the solved letter is right, denominator all true letters (`P.score`'s `acc_all`). No other plaintext truth is used during any solve.

## Texts, model, seeds

| Role | Cipher | Units file | Decides |
|---|---|---|---|
| tune | T580 B seed 900 (Genesis Latin) | `results/t587/t580_B_units.jsonl` | yes |
| held-out | T535 B seed 610 (Genesis Latin) | `results/t587/t535_B_units.jsonl` | yes |
| held-out | T580 Pliny B | `results/t814/units/t580_pliny_B.jsonl` | yes |

Order-5 backoff letter model on the Latin Bible "tail", lambda 1.0, init noise 0.001, split-move share 0.1 (T618's defaults). Solver seeds 0, 1, 2; the mdl segmentation and solver seeds are T587's (`587-<text>-seg-mdl-<seed>`, `587-<text>-mdl-<seed>`). The tune cipher is the only text any setting is fitted on; held-out cells are run once, with the frozen binary and settings.

## Reproduction gate (first, before any new method)

Rebuild `solver/` untouched and rerun T618's own machinery:

| Step | Command (existing scripts) | Pass |
|---|---|---|
| Lattice baseline, tune cipher | `t618_solve.py control` then `arms`, T580 cells | median accuracy ~.116 (T618's) |
| Truth-pinned score gap | `t618_check.py` | blind vs pinned objective gap ~870-3,712 nats (F759) |

If either does not reproduce, stop and report. These numbers become the reference scores for the gap column in this task's report.

## Method: stochastic search inside the anneal

`solver/` is copied to `solver_t844/` (`solver/` itself is never edited). Two arms, both stochastic and both inside the anneal; neither alters the objective, so the byte-identity control can still hold with the new options off.

- **Arm J — joint split+letter moves.** A share `jrate` of moves picks a word type with 2+ split candidates, picks another candidate, and in the same proposal assigns fresh letters to the units that candidate touches; the combined change is accepted or rejected by the existing Metropolis rule at the same temperature. This crosses the split/key coupling in one step: a correct re-split is adopted together with letters that make it pay, so it does not wait for the key to catch up (the whole-word collapse T618 warns of).
- **Arm T — parallel tempering.** R replicas of the lattice anneal at geometric temperatures spanning the existing schedule (the cold replica is T618's anneal, so the arm is a strict superset of the baseline); adjacent replicas swap states by the standard Metropolis-in-temperature criterion every `swap` moves. Hot replicas wander across the barrier; the cold replica (the reported one) inherits their escapes.

`jrate`, `R`, the temperature spacing and `swap` are the tunables. They are fitted on the tune cipher only, and only by the blind objective score of finished runs — never by accuracy or any truth. Both arms share the same 4x budget ceiling.

## Why this should beat the lattice baseline

The baseline is a single chain cooling from t0 to t1 from MDL splits. F759 shows its optimum is 870-3,712 nats below a reachable, correct-reading state, so the objective already prefers the right answer; the search just never gets there. The barrier is coupling: a blind split move is downhill while the key is wrong, and key moves cannot fix it while the splits are wrong, so early splits collapse toward whole words and the chain freezes. The two arms attack that mechanism, not the objective. Arm T spends the higher temperature replicas crossing the barrier the cold chain cannot; arm J removes the barrier from the move itself. Spending the allowed 4x budget on search structure here is the point, not merely a longer run of the same schedule.

## Budget and environment

Per solve at most 4 times T618's per-cell budget (128 restarts x 1,000,000 moves), i.e. 512,000,000 moves; the actual per-solve count is reported. Tuning runs only on the tune cipher; each held-out cipher runs once with 3 seeds after the freeze. At most 4 processes at `nice -n 10`, `CARGO_BUILD_JOBS=4`, one thread per process. No new downloads: the Latin Bible, Pliny and the three unit files are already in `dl/` and `results/`; `results/t844/sources.md` records that.

## Freeze-and-commit sequence

1. Commit `plan.md` and `plan.sha256` before any solve (this step).
2. Run and commit the reproduction gate.
3. Build `solver_t844`, tune the arm(s) on the tune cipher by blind score, and freeze: record the binary's sha256 and the settings.
4. Only then run each held-out cipher once with 3 seeds, with the frozen binary and settings.
5. Report every attempt, failed ones included, with per-cell accuracy, split match, and found-minus-truth-pinned score; then comment on #447 and `hc send` the coordinator.

## Controls, before any arm

| Control | Pass |
|---|---|
| byte-identical stdout, new binary with new options off, against `solver/` on the same lattice cell | byte for byte |
| true splits through the new binary's lattice path, tune cipher seed 0 | accuracy >= .98 |
| T580 mdl seed 0 through the new binary (options off) | .126, as T587 |

Every arm solve's score is recomputed in Python from its returned key and splits and must match to 1e-8, as T618 does.

## Stops

The byte-identity control fails; a reproduce-gate step fails; a lattice solve takes over 10 times the base's time on the same cell; a solve exits non-zero.

## What could mislead

- A hotter schedule or looser acceptance can reach a higher objective with a worse split match; score, not accuracy, is the tune signal precisely because accuracy is truth, and it must not steer the search. The truth-pinned gap is only a post-hoc report (as in F759).
- Only ~409 of T580's 781 inventory units carry a true letter, and the ceiling is ~.92; a search that reads near the ceiling is still short of .60 only if it follows the objective into a degenerate state. That is the failure mode to watch, and it is reported rather than tuned away.