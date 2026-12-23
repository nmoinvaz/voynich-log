# T1704: independent recount of T1653 (pooled run-length drift on the line)

**Verdict: supported.** All 12 deciding rows reproduce within the tolerances fixed in [plan.md](plan.md),
both gates come out met and the call follows: pooled p is above .05, so T1653's `refuted` (run lengths do
not drift along the line, at a size the test could see) follows from its rule. This does not exclude a drift
smaller than +.035.

## Deciding values

GC2a unless said. Tolerances of draw-based rows are 4 SE of the two-run difference plus half the last digit.

| # | Value | T1653 | Recount | Tolerance | Result |
|---:|---|---:|---:|---:|---|
| 1 | Lines | 3840 | 3840 | exact | pass |
| 2 | Mid-line tokens | 27284 | 27284 | exact | pass |
| 3 | `e` twins | 12 | 12 | exact, same pairs and counts | pass |
| 4 | `i` twins | 9 | 9 | exact, same pairs and counts | pass |
| 5 | Pooled D, 21 twins | +.0065 | +.0065 | exact | pass |
| 6 | `e` D | -.0011 | -.0011 | exact | pass |
| 7 | `i` D | +.0150 | +.0150 | exact | pass |
| 8 | IT2a pooled D | -.0002 | -.0002 | exact | pass |
| 9 | Pooled p | .3745 | .3764 | .0274 | pass |
| 10 | Forecast share at +.035 (bar .97) | .9847 | .9859 | .0069 | pass |
| 11 | Planted copies passing, of 20 (bar 18) | 20 | 19 | 5.9 | pass |
| 12 | Mean planted pooled D | +.0349 | +.0344 | .0089 | pass |

Rows 11 and 12 use T1653's calibration order. The blind run used a slightly different order and gave 19 of
20 and +.0342, also within tolerance ([blind.csv](blind.csv)). Row 11 is weak by construction: at 20 of 20
the pooled-share rule allows several copies, so the gate of 18 is the sharper check.

## Everything else

[checks.csv](checks.csv) compares 218 values: 212 match (the 12 above among them), none fails, and 6 are
single-run extremes or move probabilities that are listed and not judged. All D, side means,
length-stratified differences and twin counts by class and Currier language are exact. Steps the rule
leaves open are in [unstated.csv](unstated.csv); none changes the call.

The plan's all-at-once bisection, which T1653 reports beside its deciding control, reproduces too: `aiiin`
stops at p .5000 with a rise of +.091 (T1653: +.093), and the planted copies average +.0397 (T1653:
+.0406), 20 of 20.

## Slips and cautions in T1653's files

- In the README's class table and in score.md, `Longer` minus `Shorter` is not `D`. The two columns weight
  each side by its own tokens, `D` weights each twin by both. For `i` the columns differ by +.0059 while D
  is +.0150 (`e`: -.0021 against -.0011). The README does not say so.
- The plan says all move probabilities are set at once and names `t1653_run.sh` for the control. The
  deciding control used `t1653_control.py`, where `aiiin` stays unmoved until the other 20 are set. The
  README reports the change but not that `aiiin` is unmoved meanwhile.

No other slip was found. The input hashes in T1653's plan match the files on main.

## Method

`scripts/t1704_recount.py` was written from the reports, plans, T1639's twin list and the T442b table, and
committed with its counts (70bc1942) before any t1600, t1639 or t1653 script or JSON output was opened.
Its shuffles and copies use their own seeds, so draw-based values are independent draws. The loader keeps
letters inside braces; GC2a has none, so the older loader would give the same lines.
`scripts/t1704_check.py` was written after, and reuses the blind loader and plant.

## Exposure before the blind push

Seen: the READMEs and plans of T1653, T1639 and T1607 (with every target value above), T1639's pairs.md,
the T1600 plan, the T442b table, the tasks.csv rows of T1600, T1607, T1639, T1653 and T1704, the issue,
the file names in the result folders, and the index lines of the runner's memory notes, which hold no
T1653 value. So the recount is blind to code and JSON, not to the targets.

## Commands

From the repository root, `nice -n 10`, one process, Python 3.14 standard library. `dl` is a link to the
download folder, not committed. `<scratch>` holds the repeats.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1704_recount.py . results/t1704` | 0 |
| `python3.14 -I -B scripts/t1704_check.py . results/t1704` | 0 |
| `PYTHONHASHSEED=<0..4> python3.14 -B -s -P scripts/t1704_recount.py . <scratch>` | 0 |
| `PYTHONHASHSEED=<0..4> python3.14 -B -s -P scripts/t1704_check.py . <scratch>` | 0 |


The last two were run once per seed. Under each of the five seeds `blind.json`, `blind.csv`, `checks.csv`
and `levels.json` are byte-identical to the committed `-I` run. The first run of `t1704_check.py` exited 1
(it asked for a length-stratified value where no stratum holds both sides); fixed and rerun before any
output was kept.
