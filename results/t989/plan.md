# T989 plan (issue #592): can the Rust solver run faster with byte-identical output?

Fixed before any change to solver/. Own ciphers only; no manuscript is solved.

## Baseline

solver/ at origin/main, last touched by 71c3a35b. `cargo build --release` on the macmini (Apple M5 Pro, rustc 1.100.1).
Binary sha256 d8fc1fab54e88bfd7429f541286727ac1ae4538044e3634479df275f75956154. Its outputs on every benchmark run are in
`base_sums_macmini.txt` (sha256 of the stdout, plus the score line).

## Benchmark set

All inputs are the solver's stdin, captured by `scripts/t989_capture.py` from the scripts that build them (the
subprocess call is intercepted, so the input is exactly what VOYNICH_ANNEAL would receive). The solver seed field is then set to the
run's seed, 0 to 4. Each problem is run with seeds 0 to 4.

| Case | Problem | Built by | Solver call | Env |
|---|---|---|---|---|
| p1a | T445's problem: Spanish Bible control, design word, layout B, order 5 | t347_design_sweep.job(control, word, Spanish, B), real order | solve, 4,000,000 moves, 2 restarts, A 23 | VOYNICH_INIT_NOISE 1e-3 |
| p1b | same input | same | same | VOYNICH_INIT_NOISE 0 |
| p2 | T844/T845's solver input: T618's lattice baseline on the tune cipher (T580 text, arm L, seed 0), Latin order 5 | t618_solve.prepare/lattice/tail, then t347.solve | solve + lattice tail, 1,000,000 moves, 4 restarts (T618's probe count; the full cell is 128), A 23 | VOYNICH_INIT_NOISE 1e-3 |
| p3 | t347_design_sweep.py's defaults: Latin, design word, layout B, order 3 (VOYNICH_ORDER default), 4M x 2 | t347_design_sweep.job(control, word, Latin, B) | solve, 4,000,000 moves, 2 restarts | VOYNICH_INIT_NOISE 1e-3 |

p1a and p1b are one problem (p1) for the verdict. p1 counts as reaching the bar only if both p1a and p1b do. Three problems: p1, p2, p3.

The T844/T845 crates are not used. p2 is the lattice branch that T844 and T845 start from.
The inputs and the .lp letter tables stay outside the repo (the tables are 51 MB). Regenerate with:

    cd ~/Source/voynich-research   # D=~/Source/voynich-log/dl, W=<worktree>, B=<bench dir>
    uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B $W/scripts/t989_capture.py . $D/bible $W/scripts $D $B p3
    VOYNICH_ORDER=5 ... t989_capture.py ... p1   and   p2

## Commands

    scripts/t989_bench.py ident BIN BENCH OUT      # 4 cases x seeds 0-4 = 20 runs; OUT/sums.txt
    scripts/t989_bench.py same A/sums.txt B/sums.txt
    scripts/t989_bench.py time OLD NEW BENCH OUT   # 9 pairs per case

## Timing

Per case, 9 pairs. Pair k uses seed k mod 5; the old binary runs first on even k, the new binary first on odd k.
Both run at `nice -n 10`; at most 2 benchmark processes at a time (one pair is sequential, so 1). Time is user+sys CPU from
the child's rusage (wait4), the same kernel counters `/usr/bin/time -l` prints. Report the median per case and the signed percent
of time, (new - old) / old. Timing is on the macmini only, plus dh170 for changes that depend on the platform.

## Phase 1: exact changes

A change is kept only if `ident` output matches `base_sums_macmini.txt` for all 20 runs on the macmini and the same 20 runs on dh170
(compare dh170's own baseline build against the new build there). One commit per kept change. Order:

0. Profile with `sample` on the slowest problem (p2), at the baseline.
1. Build settings: panic = abort; target-cpu=native in solver/.cargo/config.toml; profile-guided optimization (PGO needs the
   profile file, so a kept PGO change would ship a documented build recipe rather than a binary).
2. Code candidates, from the coordinator's reading of main.rs, each to be confirmed by the profile before it is tried:
   1. At order 5 the letter table lp is A^5 f64 (about 51 MB at A 23, 95 MB at A 26), so each window lookup in the fast path is
      likely a cache and TLB miss.
   2. Exact, Linux only: allocate lp 2 MB aligned and call madvise(MADV_HUGEPAGE) through an extern "C" declaration (std only). dh170 has
      transparent huge pages set to madvise (i7-7700, 8 MB L3); test it there, and check on macOS whether it changes anything.
   3. Exact: split the window loop into an index pass and a load pass, with a prefetch of p.lp[q] ahead, keeping the summation
      order of old and new unchanged.
   4. Exact: kb.clone_from(&k) runs on every new best; copy lazily, before the next accepted move changes k, so the output is the same.
   5. Anything else the profile shows (for example the per-move ln() in klf, loop-invariant hoisting), kept exact (same floating point operations in the same order).

## Phase 2: not exact (information only)

Behind an environment flag that defaults off, never the default. Candidates: lp stored as f32; acceptance as ln(u) * cur < d instead
of exp(d / cur); an n ln n table. For each, report the time change, and over 20 seeds per problem the median final score and key
accuracy against the known key (p1, p3: letter accuracy of the decoded cipher against the plaintext; p2: the recomputed score and the
share of units whose key letter matches the truth) next to the baseline's 20 seeds.

## Verdict (fixed)

Supported if the kept phase 1 changes together cut the median time by at least 10% on at least two of the three problems with byte-identical
output (every run, both machines). Refuted if no kept phase 1 change reaches that. Phase 2 is information only.

## Writes

solver/, scripts/t989_*, results/t989/ only. Branch runs/i592-t989.
