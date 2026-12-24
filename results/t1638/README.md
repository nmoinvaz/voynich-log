# T1638: first-line drift, pooled over three glyph pairs

**Verdict: control-failed.** A planted +.04 in first lines gave an interval above 0 in 17 of 20 copies, against
a bar of 18. No observed first-line or other-line value was computed, in IT2a or ZL3b, so the hypothesis is
neither supported nor refuted. Rule and choices: [plan.md](plan.md).

## Deciding values

| Check | Bar | Value | Result |
|---|---:|---:|---|
| Planted copies with the 95% interval above 0 | 18 or more of 20 | 17 | failed |
| Planted copies with the interval below 0 | reported | 0 | |
| Unplanted copies excluding 0 | 3 or fewer of 20 | not run | stopped at the gate |
| Same-drift copies excluding 0 | 3 or fewer of 20 | not run | stopped at the gate |
| Observed pooled interval | excludes 0, or within plus or minus .03 | not computed | stopped at the gate |

The three missed copies (10, 14 and 19) had pooled values near +.022 and low ends of -.002 to -.003.

## Planted copies

All values are in [power.json](power.json) and the summary in [power.md](power.md).

| Set | Above 0 | Mean pooled | SD of pooled | Mean half-width |
|---|---:|---:|---:|---:|
| Joint, one copy with all three pairs planted (deciding) | 17 | +0.0395 | 0.0129 | 0.0230 |
| Separate, T1623's copies per pair, pooled (not deciding) | 19 | +0.0406 | 0.0112 | 0.0250 |

- The plant worked: the joint calibration put every pair's mean D within .0002 of +.04, and no resample was
  dropped.
- Pooling narrowed the half-width from about .043 per pair to .023. That is still too wide for this bar.

## The two readings of the plant

The issue says "20 planted copies (+.04 in first lines only, as T1623)". T1623 planted one pair per copy, and
a pooled interval needs all three pairs.

| Reading | Above 0 | Gate |
|---|---:|---|
| One copy of the text carries all three plants (plan, deciding) | 17 | failed |
| Three copies, one per pair, pooled | 19 | would pass |

The plan fixed the first reading before either was run, because the manuscript is one arrangement of words
that all three pairs share. The verdict depends on that choice. The second reading was not carried further.

- The plan expected a gate near a coin flip. At a per-copy rate of 85%, 18 or more in 20 has probability
  about 40%. No other copy seeds were tried.

## Not run

- The negative controls.
- The observed IT2a and ZL3b values, by pair, pooled and by Currier language.

## What the plan and the rule got wrong

- **Power.** The bar of 18 of 20 needs a per-copy rate of about 95% to be met reliably. The planted size and
  the pooled error allow about 85% to 90%. No bar was changed.
- **Base branch.** The issue names `origin/main`; the branch was made from `runs/i1226-t1623`, as the task
  asked.
- **Pooled statistic.** T1623's recommended task spoke of one D over all 65 twin pairs. The issue asks for the
  token-weighted mean of the three differences, which is what was built.

## Commands

From the repository root. Python 3.10 standard library, one process, below-normal priority (set by the
script). `<dl>` is the download folder.

| Command | Exit |
|---|---:|
| `py -3.10 -B -s scripts/t1638_run.py check` | 0 |
| `py -3.10 -B -s scripts/t1638_run.py power <dl>` | 0 |
| `py -3.10 -B -s scripts/t1638_run.py score <dl>` | 0 |
| `bash scripts/t1638_repeat.sh <dl> <scratch> 4` | 0 |

`score` reads only the gate and writes the verdict. The last command remakes `power` and `score` under
`PYTHONHASHSEED=4`, and all four outputs are byte-identical to the committed ones.
