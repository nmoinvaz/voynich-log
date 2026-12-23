# T845 plan: exact split steps alternating with key annealing

Issue #448, branch `runs/i448-t845`. Committed and sent to the coordinator before any solve. Stage 1 uses our own ciphers only; no Voynich text is solved.

## Question and decision rule

Can a better search of T618's split lattice read our own ciphers with blind word splits? F759 found a truth-pinned state 870–3,712 nats better than the blind state, so the objective can rank a good reading above the state the lattice anneal finds.

Accuracy is T587's `acc_all`: over all true letters, a hit counts only when the word's final blind split equals its true split and its letter is right. A cell's result is the median over solver seeds 0, 1, 2.

- **Supported:** median accuracy >= .60 on the tune cell and on both held-out cells.
- **Refuted:** median accuracy < .30 on both held-out cells.
- **Undecided:** anything else.

## Fixed data and scoring

| Cell | Cipher | Role |
|---|---|---|
| tune | T580 B seed 900, Genesis Latin; `results/t587/t580_B_gen.json`, token stream `results/t587/t580_B_units.jsonl` | all method choices |
| held-out 1 | T535 B seed 610; `results/t587/t535_B_units.jsonl` | one frozen run per seed |
| held-out 2 | T580 Pliny B; `results/t814/units/t580_pliny_B.jsonl` | one frozen run per seed |

The letter model is T587's order-5 Latin Bible tail model, with init noise .001. The starting segmentation, unit inventory, candidate lattice, objective and key annealer are T618's. The blind method never sees true splits, keys or plaintext. Truth is read only after a blind run finishes, to score it and to construct the separate truth-pinned diagnostic. No held-out result may change the method.

For every cell and seed, report the found state's total objective minus its truth-pinned state's total objective, in nats. The pinned diagnostic repeats F759: pin every lattice unit that has a true letter, use four restarts, and leave the other units blind. It is not a solver input and decides nothing by itself.

## Reproduction gate, before any new method

Copy `solver/` to `solver_t845/` without changing the search. Run T618's lattice arm L on the tune cell, seeds 0, 1, 2, at 128 restarts x 1,000,000 moves. Then run its truth-pinned diagnostic at four restarts.

Pass only if:

1. The three blind accuracies round to T618's .107, .116 and .137, giving median .116.
2. The pinned state scores higher on all three seeds, with gaps within 2 nats of 870, 1,660 and 3,712.
3. Python recomputation of each returned state's letter-model score agrees with the solver's printed score to 1e-8. The total objective used for the gap is computed from the returned key and splits.

Commit the raw results and gate before editing the search. A failed gate stops the task; no new method runs. After the search changes, the new binary with the new option off must also match the original binary byte for byte on the same input.

## Method: alternating exact split-coordinate sweeps

Each restart starts from T618's mdl splits and key initialization. It alternates two steps:

1. **Key step:** run a fixed block of T618's annealed key proposals, with random split moves disabled and the temperature schedule unchanged.
2. **Exact split step:** holding the key fixed, visit every word type with multiple candidates. Evaluate every candidate exactly under T618's full objective, including letter-model, letter-share and unit-reuse terms and all affected neighboring windows. Move that type to its highest-scoring candidate; ties keep the current candidate. Each choice is exact conditional on the key and all other types' current splits. Sweep order is fixed by descending token frequency, with the starting point rotated between sweeps.

This is hard coordinate alternation, not a claim of a globally exact joint E step. Keep the best complete key-and-split state over both kinds of step and all restarts. The two predeclared tune arms use key blocks of 8,192 (`E8`) and 2,048 (`E2`) proposals. `E2` takes as many full sweeps as the budget allows. Run `E8` first; run `E2` only if `E8` does not reach the support bar. If neither reaches it, report the tune outcome rather than adding an unplanned search family.

### Why this can beat the lattice baseline

T618 spends only 10% of moves on random split proposals and accepts them at the annealing temperature; just 1.1–2.3% of tokens move. The exact step instead checks every alternative and takes every improving conditional move. It therefore finds improving multi-candidate and low-temperature split changes that random sampling can miss, while the intervening key anneal retains a route out of key-local optima. The objective and candidate set do not change, so any gain is attributable to search rather than a different scoring preference.

## Compute budget and freeze sequence

At most **2 processes**, at `nice -n 10`; `CARGO_BUILD_JOBS=2` and thread pool variables set to 1. This is stricter than the issue's four-process limit.

T618's baseline budget is 128,000,000 proposals per solve. Each new-method solve gets at most **512,000,000 work units**, four times that budget. One key proposal or one candidate split evaluation counts as one work unit. Each restart has at most 1,000,000 key proposals and 128 restarts; full exact sweeps stop before the total can exceed the cap. Record key proposals, candidate evaluations, total work units, budget multiple and seconds for every solve.

1. Commit and push this plan and send its summary before any solve.
2. Run and commit the reproduction gate.
3. Implement the exact-sweep option; run compatibility and small synthetic checks before tune solves.
4. Tune only on the tune cell, recording every attempt.
5. Freeze the selected code and parameters; commit the crate's source-file sha256 list and binary sha256 before held-out runs.
6. Run each held-out cell once with seeds 0, 1, 2. No tuning or rerun after seeing its score, except a documented technical failure.
7. Report every attempt, all per-seed accuracies, split matches, objective gaps and budgets; apply the decision rule unchanged.

## Failure modes and stops

- Exact coordinate sweeps may still settle in a poor joint key/split optimum; a higher objective need not mean higher accuracy. Report both rather than treating the objective as a reading.
- A type's best candidate depends on earlier moves in the same sweep, so the sweep is not a global split optimization.
- Candidate coverage can exclude the true split; the method cannot recover those letters.
- Stop on an input checksum mismatch, a compatibility failure, an objective recomputation mismatch, a nonzero solver exit, or a budget overrun.
- Any Voynich stage 2 needs a separate plan and coordinator approval.
