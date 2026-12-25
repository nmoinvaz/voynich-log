#!/usr/bin/env bash
# Build both solvers, hash the solver input under five hash seeds, then run check 1.
# Run from the worktree root: bash scripts/t1800_check1.sh
set -u
source scripts/t1800_env.sh
out=results/t1800
(cd solver_obj && CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release --quiet) || exit 1
CARGO_TARGET_DIR="$PWD/solver_obj/target/t844ref" CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release --quiet --manifest-path solver_t844/Cargo.toml || exit 1
shasum -a 256 "$VOYNICH_ANNEAL" "$T1800_REF" | gsed "s|$PWD/||" > $out/binaries.sha256

: > $out/inputs.jsonl
for k in 0 1 2 3 4; do
  PYTHONHASHSEED=$k check "$out" inputs >> $out/inputs.jsonl
  echo "inputs PYTHONHASHSEED=$k exit $?"
done
echo "distinct input hash rows: $(sort -u $out/inputs.jsonl | wc -l | tr -d ' ')"

check "$out" check1
echo "check1 exit $?"
