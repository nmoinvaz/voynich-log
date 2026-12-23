# T1149: replay of T470 (issue #752)

## Rule
The rule in issue #752, unchanged. Supported if every decisive number reproduces exactly or files are byte-identical.

## Commands
`scripts/t1149_run.sh` runs these from `~/Source/voynich-research`. W is the worktree, D is
`~/Source/voynich-log/dl`, R is `W/results/t1149/replay`.
P is `nice -n 10 python3.14 -I -B W/scripts/t470_long_signs.py . D/bible W/scripts D`.
`VOYNICH_ANNEAL=W/solver/target/release/anneal`; `VOYNICH_APPROX` is unset.

1. `P R 2 gate` (long signs, 8 restarts x 4M moves)
2. `P R 2 gate 16000000 32` (long signs, 32 x 16M)
3. `T470_NLONG=0 P R/exploratory_plain_4m8 2 gate`
4. `T470_NLONG=0 P R/exploratory_plain_16m32 2 gate 16000000 32`
5. `P R 2 report` (rewrites t470.md with the verdict and the exploratory table)

No T470 script is patched or copied. The argument order is the one in T499's committed run commands
(issue #115), which uses the same script.

## Code and solver
- Scripts from origin/main d7c8d698. `t470_long_signs.py` changed twice after T470's gate runs:
  8a47d151 added `T470_NLONG`, `solved_check` and report lines; 2a2d5486 let the order-3 model through.
  Neither changes an order-4 solve.
- Solver: `cargo build --release` in this worktree, last solver commit 73d38a1c. Its `solver/` tree is
  identical to 0edb968c (T989), which is on runs/i592-t989 and not an ancestor of main.

## Run time and scope
One small step: both gate languages with 1 restart x 4M moves took 5.1 s wall, 9.5 s CPU (output not read).
T470's logged solve CPU sums to about 20 minutes. The whole replay is under 1 hour, so no subset.

## Compared
- Every field of the four `gate_*.jsonl` files except `wall` and `cpu`. `solved_check` is new and must
  equal the solver's score.
- The four `control_*.lines.jsonl` pairs, byte for byte.
- `t470.md` (three copies) and the four logs, with the wall and CPU columns masked. The old logs predate
  the verdict and exploratory lines, so their old lines must appear in order in the new ones.
- Every number in F563, including the tokenizer round trip on 30,000 words, which has no committed
  script: `scripts/t1149_checks.py` recomputes it with T470's `tokenize`.

Inputs are hashed in `inputs.sha256`.
