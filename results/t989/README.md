# T989: a faster Rust solver with byte-identical output

Issue #592. Baseline: `solver/` at 71c3a35b (origin/main when the plan was frozen), `cargo build --release` on the macmini.
Final: `solver/` at 0b195a45 (phase 1; the later commit 0edb968c only adds the off-by-default phase 2 flags).
Plan, benchmark set and commands: `plan.md`. Raw timings, outputs and sums: `raw/`.

## Answer

Supported. Five kept phase 1 changes cut median CPU time on the macmini by 13.1% (p1a), 13.0% (p1b), 40.6% (p2) and 19.1% (p3),
and all 20 benchmark outputs are byte-identical to the baseline on the macmini and on dh170. The dh170 timings are weaker
(-10.0%, -8.9%, -50.0%, -5.8%) and were taken under load 8 to 11, so the verdict rests on the macmini (see "dh170 timing"). Phase 2 (information only): an f32 letter table cuts a further 6.5% to 13.6% and found the same key
on all 60 runs; `ln(u)` acceptance saves nothing.

![cumulative change in CPU time](t989.svg)

## Timing, final build against baseline (macmini, Apple M5 Pro, nice 10)

Median user+sys CPU of 9 paired runs per case (old and new alternated, seeds 0 to 4 cycled). Negative is faster.

| Case | Baseline (s) | Final (s) | Change |
|---|---|---|---|
| p1a (order 5, noise 1e-3) | 1.976 | 1.718 | -13.1% |
| p1b (order 5, noise 0) | 2.017 | 1.754 | -13.0% |
| p2 (lattice, order 5) | 7.456 | 4.429 | -40.6% |
| p3 (order 3) | 0.926 | 0.749 | -19.1% |

The verdict bar (at least 10% on at least two of the three problems, p1 counting only when p1a and p1b both reach it) is met on
all three. Load on the macmini was about 16 during this run. An A/A control (baseline against a copy of itself, 9 pairs) read
-0.3%, -0.5%, +0.7% and -0.9%.

## Identity

Every kept commit was run on all 20 benchmark runs (4 cases x seeds 0 to 4); the sha256 of each full output (score line, key,
shift and lattice-choice lines) was compared with `base_sums_macmini.txt`.

| Build | Macmini | dh170 |
|---|---|---|
| baseline source (39661244 recipe) | identical by definition | 20 of 20 identical; sums equal `base_sums_macmini.txt` byte for byte (posted on #592) |
| e76a2dcf panic=abort | 20 of 20 identical | not run |
| 39312cf8 window cache | 20 of 20 identical | not run |
| e801a3f6 KL memo | 20 of 20 identical | 20 of 20 identical |
| 3c8c3f7e huge pages | 20 of 20 identical | not run alone (inside 0b195a45; the Linux branch builds and runs) |
| 0b195a45 per-type invalidation (final) | 20 of 20 identical | 20 of 20 identical |
| 0edb968c flags unset | 20 of 20 identical | 20 of 20 identical |

The dh170 runs were made by the coordinator (Linux 7.2.11 x86_64, i7-7700, 8 threads) with `scripts/t989_dh170.sh` and posted on #592.

## dh170 timing

Posted on #592 by the coordinator; load was 8 to 11 on 8 threads from another task, so these numbers are noisy.

| Case | base (s) | 0b195a45 (s) | Change | e801a3f6 (s) | 0b195a45, same pass (s) | Change |
|---|---|---|---|---|---|---|
| p1a | 16.995 | 15.299 | -10.0% | 18.005 | 16.589 | -7.9% |
| p1b | 16.961 | 15.453 | -8.9% | 17.382 | 15.730 | -9.5% |
| p2 | 67.750 | 33.867 | -50.0% | 43.228 | 33.554 | -22.4% |
| p3 | 3.322 | 3.128 | -5.8% | 3.226 | 3.150 | -2.4% |

On dh170 the bar holds only for p2; p1b and p3 fall short and p1a is at the edge, so by the plan's rule (two of three problems, p1 needing
both of its cases) the dh170 timings alone would not support the verdict. The two machines disagree on p3 (-19.1% against -5.8%) and on how
much each change contributes. The second pair of columns separates the Linux-only huge-page change on the p1 cases, where the lattice
invalidation does not run: -7.9% and -9.5% from e801a3f6 to 0b195a45. The change is kept for that.

## Profile (`sample`, debug-info build, 1 to 3 s)

| Problem | Baseline top of stack | Hot lines (baseline) |
|---|---|---|
| p1 (fast path) | `solve` 84.8%, `log` 10.8%, `exp` 4.4% (343 samples) | window loop lines 436-449 hold 76% of samples; line 446 (the lp load, a cache and TLB miss at A^5 doubles, 51 MB) alone 24% |
| p2 (lattice) | `solve` 96.1%, `log` 1.3%, `Slots::write` 1.1%, `exp` 0.9% (2273 samples) | the per-move scatter over each occurrence's order-window (lines 333-355) plus the same lp load |
| p3 (order 3) | `solve` 78%, `log` 16.5%, `exp` 3.1% (424 samples, taken on the panic=abort build) | loop with the `log` of the KL term; the table is 97 KB and stays in cache |

After the window cache, p2 still spent 22% of samples in the cache rebuild (`windows`, 330 of 1485); per-type invalidation
removed most of it.

## Changes

Kept (each its own commit, output identical on every run on the macmini):

| Commit | Change | p1a | p1b | p2 | p3 | Measured against |
|---|---|---|---|---|---|---|
| e76a2dcf | `panic = "abort"` in `[profile.release]` | -8.0% | -8.8% | -16.8% | -11.4% | baseline |
| 39312cf8 | per-type cached window list for lattice type moves | +3.1% | +5.1% | -18.4% | +6.5% | e76a2dcf |
| e801a3f6 | memoize `m ln(m/den)` per (letter, count) in the fast loop | -7.1% | -7.4% | -14.0% | -10.2% | e76a2dcf (memo on top of the cache) |
| 3c8c3f7e | letter table 2 MB aligned, `madvise(MADV_HUGEPAGE)` on Linux | +0.2% | +2.7% | +2.0% | +1.6% | e801a3f6; no-op on macOS, dh170 timing pending |
| 0b195a45 | invalidate cached window lists per type after a split move | +2.8% | +3.1% | -23.7% | +5.1% | 3c8c3f7e at load 16; p1 and p3 code paths are unchanged, so the +3 to +5% is code layout and noise |

The window cache alone slowed p1 and p3 by 3% to 7% through code layout in `solve`, not through their paths; the memo more than
recovered it. The cumulative table above is the measurement to read; the per-step rows only say where the change came from.
The huge-page change stays because it is exact, costs nothing on macOS and targets the 51 MB table on Linux; it is kept only if
the dh170 timing shows a gain, and the coordinator's chain measures that.

Why the window cache is exact: the windows a move touches are those with `ok[j]` in the union of walks from each occurrence of
the type, and `ok` and the units do not depend on the key. The weights are integers. A list `(j, w)` ascending per type gives the
same `dix` and the same summation order. A rejected split move restores all state, so only accepted split moves invalidate.

Dropped:

| Candidate | Result | Reason |
|---|---|---|
| `target-cpu=native` via `.cargo/config.toml` | +1.7%, -0.7%, +0.3%, +3.3% vs panic=abort | no gain; would also tie the build to one CPU |
| loop alignment `-align-loops=64` | -0.2%, -0.4%, -1.1%, -0.4% vs 0b195a45 | within noise |
| two-pass window loop (index pass, load pass) | +8.6%, +10.4%, -1.3%, +14.6% vs flags-off build | slower; the out-of-order core already overlaps the independent loads |
| lazy `kb.clone_from(&k)` | not built | the profile puts it at about 1% of p1 samples, under the 1% A/A noise |
| PGO | not measured | Apple's `llvm-profdata` rejects rustc's profile format; the matching one needs `rustup component add llvm-tools`, which changes `~/.rustup` outside the checkout |
| explicit prefetch of `p.lp[q]` | not built | the two-pass variant that would feed it lost 9 to 15%; no stable aarch64 prefetch intrinsic on this toolchain |
| n ln n table | not built | the `nln` term is a small part of the 3% spent in `log` in p2; the memo already removes the `log` calls in the fast loop |

## Phase 2 (not exact, information only)

`VOYNICH_APPROX=f32` stores a copy of the letter table as f32 for the move loops; `lnu` accepts with `ln(u) * cur < d`. Default is
unset, which is the exact solver. Time is the median of 9 pairs against the flags-unset build (0b195a45), macmini.

| Flags | p1a | p1b | p2 | p3 |
|---|---|---|---|---|
| f32 | -11.9% | -13.6% | -8.2% | -8.8% |
| lnu | -3.1% | -1.6% | +4.0% | -2.9% |
| f32,lnu | -13.0% | -12.9% | -6.5% | -7.0% |

Over seeds 0 to 19 per problem (20 runs), final score and key accuracy against the known key. p1 and p3 accuracy is the share of
tokens whose key letter equals the true letter. p2 accuracy is t618's `acc_all` through the same lattice choice and key.

| Problem | Flags | Median score | Median accuracy | Score range |
|---|---|---|---|---|
| p1 | none, f32, lnu, f32,lnu | -3.5477 | 0.1739 | -3.7442 to -3.2669 |
| p2 | none, f32, lnu, f32,lnu | -3.1833 | 0.1359 | -3.2811 to -3.1158 |
| p3 | none, f32, lnu, f32,lnu | -2.3518 | 0.3208 | -2.5055 to -2.1709 |

All four flag settings give the same four numbers. With `lnu` every one of the 60 outputs is byte-identical to the baseline. With
`f32` the score line differs by at most 6.4e-9 and the key lines are the same on all 60 runs. An f32 table changes a move's d by
about 1e-6, so a flip of one accept decision is possible and would send the rest of that run down another path; none showed in 60
runs. I did not look into why, so this does not show that f32 is safe at other settings or on other tables. The accuracies are low because
these are the hard design cases (p1 and p3 are the T445 and sweep-default problems; p2 is the T580 text through the lattice).

## Deviations

- Timing uses user+sys from `os.wait4` rusage per run, not `/usr/bin/time -l`. They read the same kernel counters.
- Benchmark p2 uses 4 restarts, as in the plan's frozen set, not the 128 of T844/T845.
- p2 phase 2 accuracy is t618's `acc_all` on the final lattice, not a separate unit-by-unit count.
- The per-step timings ran at different loads (about 10 to 16 on the macmini); only the cumulative table and the A/A control are
  paired against the baseline. Timings on dh170 are noisy (load 11 on 8 threads) and are not used for the verdict.
- The lattice cache's alone-effect on p1 and p3 (+3% to +7%) is code layout, found with a non-inlined helper variant (+3.0% to +5.8%),
  and was fixed by the memo, not by any change to those paths.
- One `rm -rf` of a nonexistent scratch path slipped into a command during the PGO attempt (the standing rule is `mv` to Trash);
  nothing was deleted. The PGO scratch directory was moved to Trash afterward.
- The `cfg(target_os = "linux")` huge-page code could not be compiled on the macmini (no Linux target installed); the dh170 build
  is its first compile.

## Files

- `plan.md`, `base_sums_macmini.txt`
- `raw/`: every timing CSV (`time_*.csv`), every sums file (`sums_*.txt`), `phase2/` (per-seed JSON, logs, flag timings)
- `../../scripts/t989_capture.py`, `t989_bench.py`, `t989_dh170.sh`, `t989_phase2.py`, `t989_graph.py`
- `t989.svg`
