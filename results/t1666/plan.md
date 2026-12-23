# T1666 plan: recount of T1659

Issue #1269. Independent recount of T1659 (does the build-up reset at each paragraph?). Written and
committed before any count.

## Read before the blind run

T1659 and T1647 README.md and plan.md, T1642 plan.md, T1607 plan.md, the T1659, T1647 and T1642 rows of
tasks.csv, and the GC-to-EVA table in `results/t442/t442b_tables.json`. No script of those tasks or of
their imports is opened or run until `blind.csv` is pushed. No result file of theirs is read either: the
twin lists and T1647's slope errors are remade here.

Also seen: a character and locator census of `GC2a-n.txt` and `IT2a-n.txt`, and the first 60 lines of GC2a.

## Deciding rows

Every value in the issue's hypothesis, the two gate counts and the call. All other README numbers are
compared and reported, not deciding.

| Row | T1659 | Kind | Tolerance |
|---|---|---|---|
| forecast power, `planted_c` | .9988 | from draws | P |
| forecast power, `planted_g` | .9922 | from draws | P |
| `planted_c` copies with b_c excluding 0 | 20 of 20 | draws | C |
| `planted_g` copies with b_g excluding 0 | 20 of 20 | draws | C |
| GC2a b_c, b_g | +.0690, -.0109 | exact | last printed digit |
| their four interval ends | +.0398, +.1023, -.0478, +.0276 | draws | Q |
| GC2a without first lines, b_c | +.0488 | exact | last printed digit |
| GC2a t/k b_c, b_g | -.085, -.118 | exact | last printed digit |
| IT2a b_c, b_g | +.0674, -.0174 | exact | last printed digit |
| call | supported | gates and intervals | same word, same gates |

## Tolerances

- **Exact:** |own - target| at most half of the last printed digit.
- **Q (interval end):** 4 x sqrt(2) x SEq + half the last digit. SEq = sd x sqrt(.025 x .975 / 1000) /
  0.05844 (the normal density at 1.96), sd = own bootstrap sd of that slope, 1,000 draws in both runs.
- **C (count of 20 copies):** 20 x 4 x sqrt(2 x pbar(1 - pbar) / 20), pbar = (hits_target + hits_own + 1) /
  42, when either count is 0 or 20. Otherwise 20 x 4 x sqrt(SE_t^2 + SE_o^2), SE = sqrt(p(1-p)/20). Plus .5.
  The gate (at least 18) must give the same outcome or lie inside C.
- **P (power):** 4 x sqrt(2) x |dP/dSE| x SEm + half the last digit. SEm = sd of the 20 copies' half-width
  over 1.96, over sqrt(20), from own copies. P is phi((.07/SE) - 1.96) + phi((-.07/SE) - 1.96).

The draw counts are those the plans state (1,000 resamples, 20 copies). If their code ran other counts, the
tolerances are remade with them after the blind push and both are reported.

## Verdict

supported: every deciding row passes and the gates and call follow. refuted: a row fails its bar above,
with the case named; T1659's target stands as a caveat. undecided: a check cannot run.
