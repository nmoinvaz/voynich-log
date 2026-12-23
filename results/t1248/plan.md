# T1248 plan: replay T873

Base: origin/main d1e1008a. Research checkout 816e49d8, its ZL3b-n and IT2a-n files. Seed 873 as
written in the script. One process at nice -n 10. The script uses no pool, no solver, no hash-order
drift. numpy is needed only because t862_gate imports t653_agreement.

Timing: importing the module chain and building the ZL3b T322 pairs took 0.6 s. The whole gate is
expected to take under 1 minute, so the full replay is run, with no subset.

`scripts/t1248_t873_gate.py` differs from `scripts/t873_gate.py` in one line: OUT points to
`results/t1248/replay`.

From the worktree root, with REPO=~/Source/voynich-research, DATA=~/Source/voynich-log/dl and
PY="nice -n 10 uv run -q --no-project --with numpy python -I -B":

1. `$PY scripts/t1248_t873_gate.py "$REPO" "$DATA/bible" scripts "$DATA"` (writes the replay; expect exit 2)
2. `cmp` each replayed CSV with `results/t873/`
3. `$PY scripts/t873_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify` (unchanged script, reads only; expect exit 2)
4. `$PY scripts/t1248_t873_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=promote` (expect a fixture failure)

Decisive: coverage.csv, gate.csv, margins.csv, trials.csv byte for byte, the pass/untestable
outcome, and every number in results/t873/README.md and F958. No observed y/t split is computed.
