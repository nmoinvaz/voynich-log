# T1666: recount of T1659

Issue #1269. Verdict under [the plan](plan.md): **supported**. Every deciding value of T1659 reproduces and
the call follows: in GC2a the build-up resets at each paragraph.

The blind run missed two point estimates by less than .001. The cause is one loader rule. Under the reviewed
code's rule both match to the last digit.

## Deciding values

| Value | T1659 | Blind | Under the reviewed conventions | Result |
|---|---:|---:|---:|---|
| Forecast power, `planted_c` | .9988 | .9990 | .9988 | pass |
| Forecast power, `planted_g` | .9922 | .9908 | .9922 | pass |
| `planted_c` copies, b_c excludes 0 | 20 | 20 | 20 | pass |
| `planted_g` copies, b_g excludes 0 | 20 | 20 | 20 | pass |
| GC2a b_c | +.0690 | +.06970 | +.0690 | pass |
| b_c interval | +.0398 to +.1023 | +.0366 to +.1020 | +.0398 to +.1023 | pass |
| GC2a b_g | -.0109 | -.01092 | -.0109 | pass |
| b_g interval | -.0478 to +.0276 | -.0478 to +.0265 | -.0478 to +.0276 | pass |
| Without first lines, b_c | +.0488 | +.04872 | +.0488 | pass |
| `t / k` b_c, b_g | -.085, -.118 | -.0850, -.1182 | -.085, -.118 | pass |
| IT2a b_c, b_g | +.0674, -.0174 | +.06741, -.01739 | +.0674, -.0174 | pass |
| Call | supported | supported | supported | pass |

Under the reviewed conventions the recount's own code equals T1659's `score.json` in all 288 values compared
([aligned.csv](aligned.csv)). It equals the control draws of T1659 and T1647 in 360 of 360 values each.

## Blind failures

15 of 78 rows failed blind ([blind.csv](blind.csv)): the 2 deciding point estimates, 12 other point estimates
printed to 4 places, and T1642's GC2a twin rows (14,014 against 14,001). All have one cause.

| Cause | Whose | Effect |
|---|---|---|
| A word with `!` in the file's own text is dropped (`scripts/t1642.py:48`). The blind loader applied the rule after GC rendering, where `!` has become `sh`. | Recount's reading error. T1642's plan states the rule without saying which text; T1600's plan says it, and was not read blind. | 13 extra twin rows; point estimates move by under .004 |

No fault was found in T1659's numbers.

## Null arm

`null` copies (no plant) whose b_c interval excludes 0, of 20:

| Source | Count |
|---|---:|
| T1659 | 4 |
| Recount, blind (its own loader and resampling) | 1 |
| Recount under the reviewed conventions | 4 |
| T1647, other seeds (rerun unchanged) | 0 |

T1659's 4 is reproduced draw for draw. The blind copies are different draws: the loader rule changes the
shuffles, and the resampling differs. Over the three independent sets the count is 5 of 60, against 3
expected. This does not show that the intervals are too narrow, and it does not rule it out. b_g excluded 0
in 2, 2 and 2 of 20.

## Unstated steps

[unstated.csv](unstated.csv) has all 14. Three change a printed number.

| Step | Recount's blind choice | Reviewed code | Changes |
|---|---|---|---|
| `!` rule and GC rendering | applied after rendering | applied to the file's own text too | point estimates and rows, as above |
| Page bootstrap | `choices` over pages with rows; each pair alone | `randrange` over all entering pages; pairs from the pooled resamples | interval ends, all within tolerance |
| Order of the plant's draws | twins by type | twins by glyph pair, then type | planted copies |

## Text slips

- T1659 README: "No pair has b_g above 0" is followed by "`ch / sh` and `o / qo` above 0". The first means no
  interval lies above 0.
- T1642 plan: "a word holding `?` or `!`" does not say that the file's own text is tested.
- Issue #1269 names another machine and Python 3.10. The recount ran on macOS with Python 3.14.

## Exposure

- Before the blind push: the issue body; README and plan of T1659 and T1647 (which print the target values);
  the plans of T1642 and T1607; the three tasks.csv rows; the GC table; a character and locator census and the
  first 60 lines of the transcriptions.
- No script or result file of the reviewed tasks was opened or run before commit a1ebb406. The twin lists
  were rebuilt, and match T1642's committed lists exactly.
- After it: the scripts of T1659, T1647, T1642, T1600 and T442's loaders, and T1600's plan.

## Commands

Python 3.14, standard library, `nice -n 10`, one process. `<dl>` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `bash scripts/t1666_run.sh <dl> results/t1666` (seed 0) | 0 |
| `python3.14 -I -B scripts/t1666_compare.py results/t1666` | 0 |
| `bash scripts/t1666_run.sh <dl> <scratch> 1`: `own.json` and `blind.csv` byte-identical | 0 |
| `python3.14 -I -B scripts/t1666_aligned.py <dl> <table> <score.json> results/t1666`, twice (seeds ignored, then 1): identical | 0 |
| `python3.14 -I -B scripts/t1666_aligned_arms.py <dl> <table> <control.json> results/t1666 1659 0.07` | 0 |
| `python3.14 -I -B scripts/t1666_aligned_arms.py <dl> <table> <control.json> results/t1666 1647 0.055` | 0 |
| `python3.14 -I -B scripts/t1666_checks.py results/t1666` | 0 |

`<table>` is `results/t442/t442b_tables.json`. One early launch of the aligned fit was killed (exit 144)
before it wrote anything, and was started again in the background.

Reviewed code, unchanged, on a copy of branch runs/i1262-t1659:

| Command | Exit | Output against the committed files |
|---|---:|---|
| `t1659.py check` | 0 | |
| `t1659.py power --out <scratch>` | 0 | byte-identical |
| `t1659.py control <dl> --out <scratch>` | 0 | byte-identical |
| `t1659.py score <dl> --out <scratch>` | 0 | byte-identical |
| `t1647.py check` | 0 | |
| `t1647.py power <dl> --out <scratch>` | 0 | byte-identical |
| `t1647.py control <dl> --out <scratch>` | 0 | byte-identical |
