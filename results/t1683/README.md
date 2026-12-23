# T1683: does an independent recount reproduce T1655's recto against verso drift?

**Verdict: supported.** Every deciding value of T1655 on GC2a reproduces. Rule and tolerances were fixed
before any count: [plan.md](plan.md). Every row: [checks.csv](checks.csv) (73 rows plus 3 repeat checks,
0 failing; `blind.csv` is the same rows before the repeat runs).

The reviewed scripts (t1600, t1607, t1634, t1655) were not supplied in the worktree, so they were never
read. The recount was written from the plans, READMEs and task rows only.

## Deciding values

| Value | T1655 | Recount | Tolerance | Result |
|---|---|---|---|---|
| pages, rectos / versos | 88 / 85 | 88 / 85 | exact | match |
| lines, rectos / versos | 1,789 / 1,615 | 1,789 / 1,615 | exact | match |
| twin pairs ch/sh, o/qo, t/k | 15, 22, 24 | 15, 22, 24 | exact | match |
| pooled difference | -.0090 | -.0090 | exact | match |
| pooled interval | -.0286 to +.0079 | -.0278 to +.0102 | +-.0045 | match |
| o/qo difference | -.0380 | -.0380 | exact | match |
| o/qo interval | -.0695 to -.0066 | -.0702 to -.0074 | +-.0077 | match |
| planted arm, intervals excluding 0 | 20 of 20 | 20 of 20 | +-4.36 copies | match, gate met |
| equal arm, intervals including 0 | 20 of 20 | 20 of 20 | +-4.36 copies | match, gate met |
| call | refuted | refuted (interval within -.03 to +.03) | rule | follows |

Not deciding, all matching: every D by side and every difference for ch/sh, o/qo, t/k, and for Currier A
and B (exact to the last printed digit); their interval ends; the arms' mean difference (+.0402 against
+.0435, equal -.0022 against +.0002, within .0137 and .0090); the forecasts (.985 and .993). The arms'
mean half widths (.0185 and .0187 against .0190 and .0192) are shown, not judged. All three controls'
plants reached their targets. 18 of 20 equal copies lie within the band, as T1655 says.

The pooled interval's high end differs most (+.0102 against +.0079, .0023 apart, 51% of its tolerance).
Both bootstraps are 1,000 draws of pages, and the draw scheme is not stated, so the ends cannot be exact.

IT2a (exploratory in T1655) was not rebuilt: untested, not failed.

## Unstated steps

The deterministic values match to the last digit, so the conventions below that touch them are pinned.
The last three rows touch only draw-based values.

| Step | Convention taken | Evidence |
|---|---|---|
| tags | every `<...>` removed | pinned: lines match |
| word separators | `.` and `,` | pinned |
| unmapped units (`@nnn;`, `?`, not in table) | word dropped | pinned |
| `!` | word dropped (literal reading) | pinned: keeping it as `sh` gives 1,790 / 1,616 lines and pooled -.0095 ([alt.txt](alt.txt)) |
| line minimum | 4 kept words | pinned |
| twin definition for t/k | `t` and `cth` glyphs both count | pinned: `t` alone gives 21 pairs, pooled -.0072 |
| twin weight within D | nA + nB on that side or sample | pinned by the D values |
| pair weight in the statistic | nA + nB over both sides, fixed | pinned by the pooled value |
| page drops | names ending in a digit, `fRos`, f101r, f101v, empty pages | pinned: 88 / 85 pages |
| `{...}` letters (T796) | not applicable: GC2a has no braces or brackets | no loader dependence |
| bootstrap draws | `randrange` per page, rectos then versos, `Random(1634)` | not pinned; ends within tolerance |
| interval ends | 25th and 975th smallest of 1,000 | as the plan states |
| plant calibration | own seeds, 200 copies, 16 bisection steps, draws fixed per place | not pinned; every plant reached its target |
| plant move rule | read right to left, uniform among non-family places to the right | not pinned; arms agree in outcome |

## Frame

Counted over kept pages: mid-line twin tokens (weights) are 3,702 (ch/sh), 4,762 (o/qo) and 4,267 (t/k).
T1655 does not state token counts, so none are compared.

## Repeats

| Check | Result |
|---|---|
| second run of `real` and both `control` arms | byte-identical |
| `real` under `PYTHONHASHSEED` 0 to 4 | byte-identical |
| both `control` arms under seed 3 | byte-identical |

Nothing depends on set or dict order.

## Commands

From the worktree root, `nice -n 10`, Python 3.13 standard library, at most 2 processes at a time. `dl` is
the download folder.

| Command | Exit |
|---|---:|
| `python3 -I -B scripts/t1683.py real dl results/t1683/run1` | 0 |
| `python3 -I -B scripts/t1683.py control dl results/t1683/run1 planted` | 0 |
| `python3 -I -B scripts/t1683.py control dl results/t1683/run1 equal` | 0 |
| `python3 -I -B scripts/t1683_check.py results/t1683/run1 results/t1683/blind.csv` | 0 |
| `python3 -I -B scripts/t1683_alt.py dl` | 0 |

The real count takes 2 seconds and each control arm about 1.5 minutes.

## How far this goes

- It says T1655's numbers follow from T1655's rule. It does not test the rule's own choices.
- T1655's own caveat stands: the equal-arm forecast has two readings, and under the stricter one T1655's
  control would have failed. The recount did not change that reading.
