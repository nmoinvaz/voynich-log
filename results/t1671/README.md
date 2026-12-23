# T1671: does the twin lean change from paragraph to paragraph within a page?

**Verdict: control-failed.** The power forecast failed. In `IT2a`, 226 of 1,000 planted copies
exceeded the null 99th percentile, against a bar of 970. The manuscript's paragraphs were not scored,
so this task says nothing for or against a state set at each paragraph.

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies above the null 99th percentile | 226 of 1,000 | at least 970 | **no** |
| Positive control: planted copies above the null 99th percentile | not run | at least 18 of 20 | - |
| p of the mean z² | not computed | < .01 supported, > .05 refuted | - |

The positive control was not run. The forecast is the earlier gate, and the plan stops there.

## Why the power is low (counts only)

| Count | `IT2a` | `GC2a` |
|---|---:|---:|
| Paragraphs | 772 | 775 |
| Pages with 2 or more paragraphs | 164 | 159 |
| Paragraph x pair cells with V of 2 or more | 29 | 24 |
| Pages holding those cells | 16 | 10 |
| Paragraphs holding those cells | 18 | 16 |
| Twin memberships in strata | 14,092 | 14,697 |
| Twin memberships in cells | 1,044 | 716 |

A stratum is one page, twin and fifth of the line, so most are very small. Few paragraphs reach a V
of 2. All cells are on Currier B pages.

| Mean z² of | `IT2a` | `GC2a` |
|---|---:|---:|
| Permutation null: median | 0.981 | 0.967 |
| Permutation null: 99th percentile | 1.694 | 1.841 |
| Permutation null: largest | 2.278 | 3.044 |
| Planted copies: lowest | 0.534 | 0.504 |
| Planted copies: median | 1.408 | 1.419 |
| Planted copies: highest | 2.869 | 3.231 |
| Planted copies above the 99th percentile, of 1,000 | 226 | 179 |

The middle planted copy is below the null 99th percentile. `GC2a` (exploratory) failed the same gate.

## Where the task or the plan was wrong

* The issue's design cannot detect its own plant. Cells per paragraph with the page also held, a V
  floor of 2, leave 29 cells. The forecast gate caught this before any paragraph was scored.
* The branch is based on `runs/i1266-t1663`, not `origin/main` as the issue says, on the
  coordinator's instruction.
* The forecast ran in the working shell, not detached, though it took 10 min 50 s for the two files. It
  finished with exit 0. The repeat ran detached.

No other step of the plan had to change.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.10, standard library, `nice -n 10` (Windows below-normal priority), one process.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python -B -s scripts/t1671.py check` (self-test) | a4b9fa4e | 0 |
| `bash scripts/t1671_phase.sh cells DL` | 7bf4ecd4 | 0, 0 |
| `bash scripts/t1671_phase.sh forecast DL` | 4252040f | 0, 0 |
| `bash scripts/t1671_repeat.sh DL <scratch>` | this one | 0 |

`control` and `score` were not run.

The repeat made the 4 JSON files again under `PYTHONHASHSEED=1`, after a first run under 0. All were byte-identical to the committed files.
See [repeat.log](repeat.log).

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: tokens and V per paragraph and pair.
* `forecast_*.json`: the failed gate.
* `repeat.log`: the repeat's exit codes and comparisons.
