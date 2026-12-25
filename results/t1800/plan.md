# T1800 plan: length-fair objective options in the solver

Issue #1408. A build task: no verdict and no manuscript. No Voynich text is loaded, solved or measured.
The build is usable only if all three checks below pass.

## What is built

`solver_obj/` is `solver_t844/` at d181dba7 plus the solve-mode tail option `objective NAME`.
`solver/` and `solver_t844/` are not edited.

With `LM` the letter model's log-probability over scored windows, `n` the tokens of a unit id, `M` the known
tokens, `m_c` the tokens of letter `c` and `q_c` the letter shares of the share penalty:

| NAME | Objective |
|---|---|
| current | LM - sum_c m_c ln(m_c / (M q_c)) + sum_id n ln(n / M) |
| llr | current, less ln q_c for the letter c ending each scored window |
| chan | LM - sum_c m_c ln(m_c / (M q_c)) + sum_id n ln(n / m_(letter of id)) |
| both | llr and chan together |

These are `scripts/objective_forecast.py`'s terms of the same names.

## Choices where the rule leaves a step open

- The option is for lattice solves only, the mode `t844_run.with_tail` produces. Its move types are letter moves,
  split moves, joint moves and temper swaps. A non-lattice solve (pair and shift moves) given the option aborts.
- The binary reports the objective on stderr as `objective NAME VALUE`, only when the option is given. Stdout keeps
  its format, so `objective current` can match `solver_t844` byte for byte.
- The reported value is the incrementally updated best score, plus the constant the current search leaves out
  (the starting stream's sum n ln(n / M)). It is not recomputed from the returned state.
- The first stdout number stays the letter model's log-probability per window under every NAME.
- "Byte-identical output" means stdout.

## Cell, loader and builds

- Text `t580`, mdl seed 0, read by `t844_run.prepare` from `results/t587/t580_B_units.jsonl`
  (`t580_B_gen.json` is that file's generation record). No IVTFF file is loaded.
- Order-5 Latin letter model, lattice of all splits, split-move share 0.1, lambda 1.0, t0 2.0, t1 0.01,
  init noise 0.001. Solver seed from `Random("587-t580-mdl-0")`, as T844.
- `REPO` `~/Source/voynich-research`, bibles `~/Source/voynich-log/dl/bible`, `DL` `~/Source/voynich-log/dl`.
- Both binaries are built from this worktree with `CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release`.
  The reference build's target folder is `solver_obj/target/t844ref`, so nothing is written under `solver_t844/`.

Search configurations, the text after the lattice in the solver input:

| Config | Tail |
|---|---|
| plain | none |
| temper | `temper 8 10000 1.5` (T844's frozen search) |
| joint | `joint 0.1 temper 8 10000 1.5` |

## Check 1: byte identity, run first

4 restarts x 20,000 moves. For each config, the new binary with no option and with `objective current` must give
the same stdout bytes as `solver_t844`. The same stream without a lattice, no option, must also match.

Pass: all 7 comparisons identical. If any differs, stop: checks 2 and 3 are not run.

## Check 2: reported objective

4 restarts x 200,000 moves. For each NAME and config (12 solves), rescore the returned key and splits with
`objective_forecast.terms` and take `|reported - term| / |term|`.

Pass: all 12 at most 1e-6.

Reported, not deciding: the per-window value against `terms`' `per_letter`; the smallest relative gap from the
reported value to the three other terms (the check can tell the NAMEs apart only if this exceeds 1e-6); word types
whose split moved.

## Check 3: speed

4 restarts x 200,000 moves. Moves per second = move attempts (restarts x moves x replicas) over CPU seconds (user
plus system, from `wait4`), after subtracting the median CPU seconds of the same input at 0 moves. CPU time, since
the machine runs other jobs.

One process at a time. 5 rounds. A round runs, per config, `solver_t844`, then the new binary with no option,
`current`, `llr`, `chan` and `both`, then `solver_t844` again. Even rounds run the variants in reverse order.
A variant's ratio in a round is its speed over the mean of the round's two reference speeds.

Pass: every median ratio (5 variants x 3 configs) is within [0.85, 1.15].

A/A control: the median over rounds of the second reference speed over the first must lie within [0.95, 1.05] in
each config. Otherwise the timing is too noisy to decide: wait for a quieter machine and rerun check 3 once. If it
is still noisy, check 3 is not passed.

Reported, not deciding: ratios without the startup subtraction, and wall seconds.

Each NAME follows its own search path, so its moves cost differently. The check compares whole solves, as the
rule says, and cannot separate code overhead from that.

## Repeats and order

- Checks 1 and 2 run twice; their outputs must be byte-identical. Timings are not expected to repeat.
- The solver input is hashed (without the letter model's temporary path) under `PYTHONHASHSEED` 0 to 4. If the five
  hashes agree, no value depends on set order, and the checks run under seed 0.

## Not done

No accuracy is read and no cipher is scored beyond these checks. No bar changes after a value is seen.
