# T1137: replay of T450

**Verdict: refuted by the rule declared in plan.md. Three printed drift p values differ.** The cause is Python's hash seed.
Every miss count, match mark, control outcome and verdict line is unchanged, as is every count and trait value F546 quotes.
One F546 figure moved: its "about 3e-5" drift gap to T448 is up to 7.1e-5 here (drift rho, declared not decisive).

plan.md declared every trait cell at printed precision decisive, and expected the same drift p. That expectation was wrong.
Reading "decisive" as only the numbers T450's rule or F546 use would give supported. That choice was not made in advance, so it is not applied here.

## The differing cells

| Layout | Text | T450 p | Replay p | T450 (file:line) | Replay (file:line) | Printed table line, both |
|---|---|---:|---:|---|---|---|
| A | TableSeq | 0.960 | 0.965 | results/t450/res_A.json:80 | results/t1137/replay/res_A.json:80 | t450.md:25 |
| A | TableRand | 0.751 | 0.746 | results/t450/res_A.json:114 | results/t1137/replay/res_A.json:114 | t450.md:25 |
| B | FigRand | 0.244 | 0.239 | results/t450/res_B.json:148 | results/t1137/replay/res_B.json:148 | t450.md:43 |

None is near a threshold. The drift rule needs rho >= .1 and p < .01, and these have rho below .03.

## Cause

`js()` (scripts/t156_161.py:102) sums over a set, so rho moves with the hash seed. `-I` leaves the seed random.
p is (1 + hits) / 201, so a small move in rho can shift a permutation or more.

`scripts/t1137_hashseed.py` ran 50 seeds (hashseed.csv, seeds.md). Seeds 1-3 were planned; 4-50 were added after seeing the diff.
All three T450 p values and all three replay p values occur among them. Every T450 rho lies inside the 50-seed range.
The drift rule's outcome is the same under all 50 seeds for every text. Seed 1 run twice gives identical bytes.

![Drift p over 50 hash seeds](drift_p_seeds.svg)

## Prose in T450's REPORT.md that is looser than its data (not decisive)

- "rho varies about 1e-5 with PYTHONHASHSEED": over 50 seeds the six control-2 cells span 5.2e-5 to 2.4e-4, and TableSeq A spans 5.1e-3.
  The 1e-3 tolerance of its exploratory re-read still holds for those six.
- "drift rho differs by about 3e-5" (also in F546): true of T450's run (largest 3.4e-5). The replay's largest is 7.1e-5.
- "near-repeat +273% to +655%": holds for TableSeq and TableCol. FigRot, also structured, is +227% / +218% in T450's own table.

## Commands

Run from the worktree root (origin/main 1483b259). No solver is called and no old script was patched.

| Command | Exit | Time |
|---|---:|---:|
| `sh scripts/t1137_run.sh WORK`: controls | 0 | <1 s |
| `sh scripts/t1137_run.sh WORK`: A (in parallel with B) | 0 | 7 s |
| `sh scripts/t1137_run.sh WORK`: B | 0 | 11 s |
| `sh scripts/t1137_run.sh WORK`: report | 0 | <1 s |
| `python3.14 -I -B scripts/t1137_compare.py` | 0 | |
| `PYTHONHASHSEED=n python3.14 -P -s -B scripts/t1137_hashseed.py`, n = 1-50, 2 at a time | 0 | 2 min |
| `python3.14 -I -B scripts/t1137_seeds.py` | 0 | |
| `python3.14 -I -B scripts/t1137_graph.py` | 0 | |

The exact arguments of each T450 phase are in `scripts/t1137_run.sh`; exit codes are also in run.log.
The script writes no generated texts and no replayed file exceeds 100 kB, so there is no texts.sha256.

## Files

| File | Byte-identical |
|---|---|
| control1.md | yes |
| run_A.log | yes |
| run_B.log | yes |
| t450.md | no: drift only (6 control-2 lines, 2 table rows) |
| res_A.json | no |
| res_B.json | no |

Not compared: time_A.txt, time_B.txt (timings), plan.md, REPORT.md and sources.md (hand-written).
sources.md's two page hashes were not checked: the pages are not on this machine and the script does not read them.

## Every compared number

compare.csv holds all 234 values of res_A.json and res_B.json at full precision; 30 are not bit-equal.
Outside drift, the 9 unequal values (R, edge, reset) differ by at most 3.6e-15 relative (likely x86 vs arm64 libm; not tested).

Printed values follow. A cell that changed is bold, as **T450 → replay**; all others are equal.

### Printed values, Layout A

| Trait | Voynich | Bible plain | Pliny plain | Timm | TableSeq | TableCol | TableRand | FigRot | FigRand |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Edge MI excess | +0.119 | +0.050 ✗ | +0.062 ✗ | +0.018 ✗ | +0.292 ✗ | +0.354 ✗ | +0.000 ✗ | +0.144 ✓ | -0.002 ✗ |
| R (edge / within-word) | 0.08 | 0.07 ✓ | 0.09 ✓ | 0.01 ✗ | 0.43 ✗ | 0.52 ✗ | 0.00 ✗ | 0.18 ✗ | -0.00 ✗ |
| Line reset (across / within) | 0.00 | 1.20 ✗ | 0.87 ✗ | 2.29 ✗ | 1.08 ✗ | 1.08 ✗ | 0.05 ✓ | 0.90 ✗ | 5.60 ✗ |
| Word-pair MI excess | +0.060 | +0.197 ✗ | +0.168 ✗ | +0.056 ✓ | +1.678 ✗ | +1.712 ✗ | -0.001 ✗ | +5.080 ✗ | -0.010 ✗ |
| Near-repeat excess | +24.9% | -33.0% ✗ | -12.3% ✗ | +15.2% ✗ | +273.0% ✗ | +454.3% ✗ | +6.0% ✗ | +226.6% ✗ | +0.0% ✗ |
| Types with a one-edit neighbor | 99.9% | 58.6% ✗ | 54.6% ✗ | 97.3% ✓ | 100.0% ✓ | 100.0% ✓ | 100.0% ✓ | 100.0% ✓ | 100.0% ✓ |
| Halves MI / entropy | +0.189 | +0.290 ✗ | +0.185 ✓ | +0.281 ✗ | +0.282 ✗ | +0.291 ✗ | +0.295 ✗ | +nan ✗ | +nan ✗ |
| Vocabulary drift (rho, p) | +0.27, p 0.005 | +0.18, p 0.005 ✓ | +0.47, p 0.005 ✓ | +0.09, p 0.025 ✗ | **-0.03, p 0.960 ✗ → -0.03, p 0.965 ✗** | -0.01, p 0.582 ✗ | **-0.02, p 0.751 ✗ → -0.02, p 0.746 ✗** | +0.08, p 0.050 ✗ | -0.01, p 0.577 ✗ |
| Types per 10k tokens | 2,966 | 2,649 ✓ | 4,272 ✗ | 2,121 ✗ | 816 ✗ | 816 ✗ | 814 ✗ | 84 ✗ | 84 ✗ |
| End lock MF | 0.775 | 0.353 ✗ | 0.327 ✗ | 0.715 ✓ | 0.360 ✗ | 0.350 ✗ | 0.352 ✗ | 0.679 ✓ | 0.685 ✓ |
| Word-length CV (signs) | 0.390 | 0.492 ✗ | 0.488 ✗ | 0.327 ✓ | 0.000 ✗ | 0.000 ✗ | 0.000 ✗ | 0.000 ✗ | 0.000 ✗ |
| Last-sign share R_last | 0.491 | 0.750 ✗ | 0.757 ✗ | 0.515 ✓ | 0.236 ✗ | 0.249 ✗ | 0.254 ✗ | 0.221 ✗ | 0.222 ✗ |
| Traits missed (of 12) | - | 9 | 9 | 7 | 11 | 11 | 10 | 9 | 10 |

### Printed values, Layout B

| Trait | Voynich | Bible plain | Pliny plain | Timm | TableSeq | TableCol | TableRand | FigRot | FigRand |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Edge MI excess | +0.225 | +0.031 ✗ | +0.034 ✗ | +0.018 ✗ | +0.340 ✗ | +0.362 ✗ | +0.000 ✗ | +0.146 ✗ | -0.000 ✗ |
| R (edge / within-word) | 0.14 | 0.05 ✗ | 0.05 ✗ | 0.01 ✗ | 0.50 ✗ | 0.53 ✗ | 0.00 ✗ | 0.18 ✗ | -0.00 ✗ |
| Line reset (across / within) | 0.01 | 1.04 ✗ | 0.51 ✗ | 1.57 ✗ | 1.15 ✗ | 1.18 ✗ | 0.09 ✓ | 1.03 ✗ | -19.42 ✗ |
| Word-pair MI excess | +0.082 | +0.106 ✗ | +0.048 ✗ | +0.056 ✗ | +1.724 ✗ | +1.710 ✗ | +0.001 ✗ | +5.082 ✗ | +0.000 ✗ |
| Near-repeat excess | +29.4% | -37.6% ✗ | +16.2% ✗ | +22.5% ✓ | +442.6% ✗ | +654.9% ✗ | +5.1% ✗ | +218.2% ✗ | -0.6% ✗ |
| Types with a one-edit neighbor | 99.7% | 58.6% ✗ | 66.4% ✗ | 97.3% ✓ | 100.0% ✓ | 100.0% ✓ | 100.0% ✓ | 100.0% ✓ | 100.0% ✓ |
| Halves MI / entropy | +0.259 | +0.315 ✓ | +0.174 ✗ | +0.281 ✓ | +0.300 ✓ | +0.304 ✓ | +0.304 ✓ | +nan ✗ | +nan ✗ |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | +0.18, p 0.005 ✓ | +0.23, p 0.005 ✓ | +0.17, p 0.005 ✓ | -0.04, p 0.985 ✗ | -0.04, p 0.955 ✗ | -0.03, p 0.896 ✗ | -0.08, p 0.995 ✗ | **+0.02, p 0.244 ✗ → +0.02, p 0.239 ✗** |
| Types per 10k tokens | 2,307 | 2,649 ✓ | 4,896 ✗ | 2,121 ✓ | 816 ✗ | 816 ✗ | 814 ✗ | 84 ✗ | 84 ✗ |
| End lock MF | 0.814 | 0.335 ✗ | 0.294 ✗ | 0.715 ✓ | 0.359 ✗ | 0.350 ✗ | 0.351 ✗ | 0.680 ✓ | 0.686 ✓ |
| Word-length CV (signs) | 0.354 | 0.487 ✗ | 0.482 ✗ | 0.327 ✓ | 0.000 ✗ | 0.000 ✗ | 0.000 ✗ | 0.000 ✗ | 0.000 ✗ |
| Last-sign share R_last | 0.615 | 0.768 ✓ | 0.722 ✓ | 0.514 ✓ | 0.250 ✗ | 0.263 ✗ | 0.269 ✗ | 0.224 ✗ | 0.223 ✗ |
| Traits missed (of 12) | - | 8 | 10 | 4 | 10 | 10 | 9 | 10 | 10 |

### Drift rho and p at full precision

| Layout | Text | T450 rho | Replay rho | T450 p | Replay p |
|---|---|---:|---:|---:|---:|
| A | Voynich | 0.26743107 | 0.26753597 | 0.004975 | 0.004975 |
| A | Bible plain | 0.18262559 | 0.18261101 | 0.004975 | 0.004975 |
| A | Pliny plain | 0.47477696 | 0.47489382 | 0.004975 | 0.004975 |
| A | Timm | 0.08815065 | 0.08818160 | 0.024876 | 0.024876 |
| A | TableSeq | -0.03271408 | -0.03464097 | 0.960199 | 0.965174 |
| A | TableCol | -0.00961694 | -0.00952588 | 0.582090 | 0.582090 |
| A | TableRand | -0.01812530 | -0.01727151 | 0.751244 | 0.746269 |
| A | FigRot | 0.07765017 | 0.07770240 | 0.049751 | 0.049751 |
| A | FigRand | -0.00631260 | -0.00632162 | 0.577114 | 0.577114 |
| B | Voynich | 0.25459946 | 0.25458362 | 0.004975 | 0.004975 |
| B | Bible plain | 0.18167522 | 0.18169670 | 0.004975 | 0.004975 |
| B | Pliny plain | 0.23348384 | 0.23355290 | 0.004975 | 0.004975 |
| B | Timm | 0.17404793 | 0.17401797 | 0.004975 | 0.004975 |
| B | TableSeq | -0.03627024 | -0.03655597 | 0.985075 | 0.985075 |
| B | TableCol | -0.03961793 | -0.03953840 | 0.955224 | 0.955224 |
| B | TableRand | -0.03157420 | -0.03168294 | 0.895522 | 0.895522 |
| B | FigRot | -0.07615462 | -0.07618777 | 0.995025 | 0.995025 |
| B | FigRand | 0.01802270 | 0.01806261 | 0.243781 | 0.238806 |

### Numbers quoted in F546 and REPORT.md

| Source | Claim | Replay | Holds |
|---|---|---|---|
| F546 | Lull variants miss 9-11 of 12 on A | 9 to 11 | yes |
| F546 | and 9-10 on B | 9 to 10 | yes |
| F546 | plain Latin misses 9 / 8 | 9 / 8 | yes |
| F546 | Timm misses 7 / 4 | 7 / 4 | yes |
| F546 | never fewer than plain Latin | all variants >= Bible plain | yes |
| F546 | always more than Timm | all variants > Timm | yes |
| F546 | TableSeq 11/10 | 11/10 | yes |
| F546 | FigRot 9/10 | 9/10 | yes |
| F546 | TableRand 10/9 | 10/9 | yes |
| F546, REPORT | edge MI +.29 / +.34 vs +.12 / +.23 | +0.29 +0.34 +0.12 +0.23 | yes |
| F546, REPORT | end lock .36 vs .78 / .81 | 0.36 0.36 0.78 0.81 | yes |
| F546, REPORT | word-length CV 0 vs .35-.39 | 0.000 vs 0.35-0.39 | yes |
| F546, REPORT | types 816 or 84 per 10k vs 2,966 / 2,307 | [84, 814, 816] vs [2966, 2307] | yes |
| F546, REPORT | 816 distinct cells, 84 headings, 1,680 positions, BCTB in 7 columns, control 1 passes | control1.md | yes |
| F546 | harness reproduction failed at 1e-9 | Passes: False | yes |
| F546, REPORT | on drift only, in 6 cells | 6 cells: ['drift'] | yes |
| F546, REPORT | drift rho differs from T448 by about 3e-5 | largest 7.1e-05 | NO |
| REPORT | p values equal T448's in control 2 | 6 cells | yes |
| REPORT | exploratory re-read passes | True | yes |
| F546, REPORT | verdict control-failed as written, refuted exploratively | both lines | yes |
| REPORT | miss table A: [7, 9, 9, 11, 11, 10, 9, 10] | [7, 9, 9, 11, 11, 10, 9, 10] | yes |
| REPORT | miss table B: [4, 8, 10, 10, 10, 9, 10, 10] | [4, 8, 10, 10, 10, 9, 10, 10] | yes |
| REPORT | FigRot ties plain Latin in A, 9 vs 9 | 9 vs 9 | yes |
| REPORT | TableSeq misses edge and end lock in both layouts | match flags | yes |
| REPORT | TableSeq matches halves in B only | A False, B True | yes |
| REPORT | only the figure variants hit the end-lock band (.68) | ['FigRand', 'FigRot'], 0.68 0.68 0.68 0.69 | yes |
| REPORT | figure variants have halves undefined | nan | yes |
| REPORT | word-pair MI +1.7 to +5.1 vs +.06 / +.08 | +1.7 to +5.1 vs ['+0.06', '+0.08'] (TableSeq, TableCol, FigRot) | yes |
| REPORT | near-repeat +273% to +655% vs +25% / +29% | +273% to +655% vs [25, 29] (TableSeq, TableCol only) | yes |
| REPORT | no vocabulary drift in any Lull variant | no variant passes the drift rule | yes |
| REPORT | TableRand edge MI 0.000 | 0.000 0.000 | yes |
| REPORT | only the one-edit-neighbor trait is matched by all | ['oneedit'] | yes |

The one NO is the non-decisive rho gap described above.
