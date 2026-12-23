# T1044: replay of T432

**supported.** T432's two committed scripts, run unchanged, give `t432.md`, `t432b.md` and `t432.log` byte-identical to `results/t432/` (`cmp`).

## Commands

Commands as in `plan.md`, each under `gtimeout 3600`, one process at `nice -n 10`, full replay, no wrapper or patched copy.

| Script | Exit code | Outputs in `results/t1044/replay/` |
|---|---:|---|
| `scripts/t432_zodiac_count.py` | 0 | `t432.md`, `t432.log` |
| `scripts/t432b_zodiac_checks.py` | 0 | `t432b.md`, `t432b.log` |

`t432b.log` is new: T432 kept no log for T432b. Data SHA-256 values are in `plan.md`.

## Findings row F488 (`findings.csv:489`)

| Claim | Logged | Replayed | Match |
|---|---|---|---|
| mean abs rho ZL / IT2a | .35 / .33 | .350 / .330 | yes |
| signed mean rho ZL / IT2a | +.22 / +.21 | +.217 / +.205 (full value .20460, `replay/t432.log:6`) | ZL yes; IT2a rounds to +.20 |
| rings rising | 15 of 20 | 15 of 20 | yes |
| glyphs p ZL / IT2a, bar | .0055 / .0151, .0167 | .0055 / .0151, .05/3 = .0167 | yes |
| i p | .99 | .9915 / .9909 | yes |
| e p | .93-.96 | .9286 / .9562 | yes |
| per-ring rho range | -.49 to +.69 | -.49 to +.69 | yes |
| planted i tally | flagged 10/10, p <= .0025 | 10/10, largest p .0025 | yes |
| clock order p | .007 | .0072 | yes |
| first or edge labels dropped, p | .0006-.0012 | .0006, .0012 | yes |
| other labels | 130 L0 labels in 8 runs, signed +.01 | 130, 8, +.008 | yes |
| labels read | ZL and IT2a, same 258 | 258 each, same per-ring counts | yes |

## Disagreement

F488 (and the T1044 hypothesis) give the IT2a signed mean as +.21. The result files give +.205 and the unrounded value is +.2046, so two decimals give +.20.
This looks like rounding twice. It is a slip in the ledger text, not a replay difference, and no verdict depends on it.

F488 says ZL and IT2a read the same 258 labels. The scripts print only counts. A separate check found the same 299 `Lz` locus ids in both files.

Not checked: the interpretive statement that a counting tally would give rho near 1, and the history of the broken first clock null.

## Every compared line of the result files

| File, line and item | Logged | Replayed | Match |
|---|---|---|---|
| t432.md:5 ZL | 20, 258, 19, 10, 10, 10, 10, 10, 15, 9, 12, 11, 18, 12, 18, 12, 20, 10, 16, 10, 16, 10 | 20, 258, 19, 10, 10, 10, 10, 10, 15, 9, 12, 11, 18, 12, 18, 12, 20, 10, 16, 10, 16, 10 | yes |
| t432.md:6 IT2a | 20, 258, 19, 10, 10, 10, 10, 10, 15, 9, 12, 11, 18, 12, 18, 12, 20, 10, 16, 10, 16, 10 | 20, 258, 19, 10, 10, 10, 10, 10, 15, 9, 12, 11, 18, 12, 18, 12, 20, 10, 16, 10, 16, 10 | yes |
| t432.md:12 0 | 0.400, 0.0005 | 0.400, 0.0005 | yes |
| t432.md:13 1 | 0.450, 0.0005 | 0.450, 0.0005 | yes |
| t432.md:14 2 | 0.397, 0.0005 | 0.397, 0.0005 | yes |
| t432.md:15 3 | 0.437, 0.0005 | 0.437, 0.0005 | yes |
| t432.md:16 4 | 0.435, 0.0005 | 0.435, 0.0005 | yes |
| t432.md:17 5 | 0.438, 0.0005 | 0.438, 0.0005 | yes |
| t432.md:18 6 | 0.426, 0.0005 | 0.426, 0.0005 | yes |
| t432.md:19 7 | 0.368, 0.0020 | 0.368, 0.0020 | yes |
| t432.md:20 8 | 0.377, 0.0025 | 0.377, 0.0025 | yes |
| t432.md:21 9 | 0.399, 0.0010 | 0.399, 0.0010 | yes |
| t432.md:23 Control flagged in 10/10 seeds | 10, 10 | 10, 10 | yes |
| t432.md:29 ZL i glyphs | 0.134, +0.054, 0.9915 | 0.134, +0.054, 0.9915 | yes |
| t432.md:30 ZL e glyphs | 0.157, +0.021, 0.9562 | 0.157, +0.021, 0.9562 | yes |
| t432.md:31 ZL glyphs | 0.350, +0.217, 0.0055 | 0.350, +0.217, 0.0055 | yes |
| t432.md:32 IT2a i glyphs | 0.133, +0.055, 0.9909 | 0.133, +0.055, 0.9909 | yes |
| t432.md:33 IT2a e glyphs | 0.165, +0.039, 0.9286 | 0.165, +0.039, 0.9286 | yes |
| t432.md:34 IT2a glyphs | 0.330, +0.205, 0.0151 | 0.330, +0.205, 0.0151 | yes |
| t432b.md:3 Locus order (as T432, ZL) | 0.350, +0.217, 0.0056, 15, 20 | 0.350, +0.217, 0.0056, 15, 20 | yes |
| t432b.md:5 per-ring rho (20) | +0.18, +0.69, -0.26, -0.10, +0.66, +0.35, -0.19, +0.57, +0.35, +0.28, +0.43, +0.46, +0.01, +0.56, +0.18, +0.16, -0.29, -0.49, +0.63, +0.16 | +0.18, +0.69, -0.26, -0.10, +0.66, +0.35, -0.19, +0.57, +0.35, +0.28, +0.43, +0.46, +0.01, +0.56, +0.18, +0.16, -0.29, -0.49, +0.63, +0.16 | yes |
| t432b.md:7 Clock order (20 rings with every clock position) | 20, 1.000, 0.347, +0.214, 0.0072 | 20, 1.000, 0.347, +0.214, 0.0072 | yes |
| t432b.md:9 first label dropped | 0.401, +0.299, 0.0006 | 0.401, +0.299, 0.0006 | yes |
| t432b.md:11 first and last dropped | 0.416, +0.256, 0.0012 | 0.416, +0.256, 0.0012 | yes |
| t432b.md:17 Lf | 0, 0, , , ,  | 0, 0, , , ,  | yes |
| t432b.md:18 L0 | 8, 130, 0.184, +0.008, 2 of 8, 0.3425 | 8, 130, 0.184, +0.008, 2 of 8, 0.3425 | yes |
| t432b.md:19 Ls | 1, 12, 0.293, -0.293, 0 of 1, 0.3619 | 1, 12, 0.293, -0.293, 0 of 1, 0.3619 | yes |
| t432b.md:20 Ln | 2, 18, 0.493, -0.493, 0 of 2, 0.0930 | 2, 18, 0.493, -0.493, 0 of 2, 0.0930 | yes |
| t432b.md:21 Lt | 0, 0, , , ,  | 0, 0, , , ,  | yes |
| t432b.md:22 Lc | 0, 0, , , ,  | 0, 0, , , ,  | yes |
| t432.log:1 ZL i glyphs | 0.13365783908391668 0.05409696764090804 0.9915008499150085 | 0.13365783908391668 0.05409696764090804 0.9915008499150085 | yes |
| t432.log:2 ZL e glyphs | 0.1565505768835187 0.020743795859139026 0.9562043795620438 | 0.1565505768835187 0.020743795859139026 0.9562043795620438 | yes |
| t432.log:3 ZL glyphs | 0.350157930122857 0.21718474846945726 0.005499450054994501 | 0.350157930122857 0.21718474846945726 0.005499450054994501 | yes |
| t432.log:4 IT2a i glyphs | 0.1326310105827699 0.05453362734469989 0.9909009099090091 | 0.1326310105827699 0.05453362734469989 0.9909009099090091 | yes |
| t432.log:5 IT2a e glyphs | 0.16478684732390556 0.03880158891003349 0.9286071392860714 | 0.16478684732390556 0.03880158891003349 0.9286071392860714 | yes |
| t432.log:6 IT2a glyphs | 0.3299409077539685 0.20460385448982518 0.0150984901509849 | 0.3299409077539685 0.20460385448982518 0.0150984901509849 | yes |
| t432.log:11 ZL | 20, 258, 19, 10, 10, 10, 10, 10, 15, 9, 12, 11, 18, 12, 18, 12, 20, 10, 16, 10, 16, 10 | 20, 258, 19, 10, 10, 10, 10, 10, 15, 9, 12, 11, 18, 12, 18, 12, 20, 10, 16, 10, 16, 10 | yes |
| t432.log:12 IT2a | 20, 258, 19, 10, 10, 10, 10, 10, 15, 9, 12, 11, 18, 12, 18, 12, 20, 10, 16, 10, 16, 10 | 20, 258, 19, 10, 10, 10, 10, 10, 15, 9, 12, 11, 18, 12, 18, 12, 20, 10, 16, 10, 16, 10 | yes |
| t432.log:18 0 | 0.400, 0.0005 | 0.400, 0.0005 | yes |
| t432.log:19 1 | 0.450, 0.0005 | 0.450, 0.0005 | yes |
| t432.log:20 2 | 0.397, 0.0005 | 0.397, 0.0005 | yes |
| t432.log:21 3 | 0.437, 0.0005 | 0.437, 0.0005 | yes |
| t432.log:22 4 | 0.435, 0.0005 | 0.435, 0.0005 | yes |
| t432.log:23 5 | 0.438, 0.0005 | 0.438, 0.0005 | yes |
| t432.log:24 6 | 0.426, 0.0005 | 0.426, 0.0005 | yes |
| t432.log:25 7 | 0.368, 0.0020 | 0.368, 0.0020 | yes |
| t432.log:26 8 | 0.377, 0.0025 | 0.377, 0.0025 | yes |
| t432.log:27 9 | 0.399, 0.0010 | 0.399, 0.0010 | yes |
| t432.log:29 Control flagged in 10/10 seeds | 10, 10 | 10, 10 | yes |
| t432.log:35 ZL i glyphs | 0.134, +0.054, 0.9915 | 0.134, +0.054, 0.9915 | yes |
| t432.log:36 ZL e glyphs | 0.157, +0.021, 0.9562 | 0.157, +0.021, 0.9562 | yes |
| t432.log:37 ZL glyphs | 0.350, +0.217, 0.0055 | 0.350, +0.217, 0.0055 | yes |
| t432.log:38 IT2a i glyphs | 0.133, +0.055, 0.9909 | 0.133, +0.055, 0.9909 | yes |
| t432.log:39 IT2a e glyphs | 0.165, +0.039, 0.9286 | 0.165, +0.039, 0.9286 | yes |
| t432.log:40 IT2a glyphs | 0.330, +0.205, 0.0151 | 0.330, +0.205, 0.0151 | yes |
| t432.log:44 exit | 0 | 0 | yes |
