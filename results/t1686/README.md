# T1686: the run-length lean does not follow page size

Issue #1289. **Verdict: refuted** (`IT2a`, deciding). With page size permuted within Currier language
and section, the pooled Spearman rho between a page's words per full line and its run-length score is
.239, two-sided p .61. Section alone gives a mean rho of .282.

The test is in effect Currier B only: 53 scored pages. Language A had 2 scored pages and was left out.

![Run-length score against words per full line](score.svg)

## Deciding values

| Value | Bar | `IT2a` |
|---|---|---|
| Forecast: planted copies with p < .01 | at least 970 of 1,000 | 1,000 (largest p .0076) |
| Positive control: planted copies with p < .01 | at least 18 of 20 | 20 (largest p .0002) |
| Manuscript: two-sided p | < .01 supported, > .05 refuted | .614 |

Beside the control, the unplanted null arm gave p below .01 in 0 of 20 copies, and below .05 in 0.

The manuscript's rho is positive, which is the sign the physical story predicts. It is still below the
within-section mean, so the positive raw value comes from sections differing: bath pages have fewer
words to a line (mean 8.6) and shorter runs (mean score -1.3), recipe pages more words (10.9) and
longer runs (+1.5). The plan's `p_absolute` reading gives .69, the same verdict.

## Reported, not deciding (`IT2a`, Currier B)

| Score | Pages | Rho | Null mean | Null 2.5% to 97.5% | p |
|---|---|---|---|---|---|
| run length, both classes (deciding) | 53 | .239 | .282 | .133 to .430 | .614 |
| `e` runs | 53 | .230 | .198 | .056 to .341 | .650 |
| `i` runs | 52 | .138 | .240 | .070 to .402 | .252 |
| T1663 glyph-pair score | 53 | .475 | .509 | .385 to .634 | .651 |

Every reading is positive and none leaves its null. Pooled and Currier B values are the same, since B
is the only language left.

## `GC2a`: control-failed, not scored

| Value | Bar | `GC2a` |
|---|---|---|
| Forecast: planted copies with p < .01 | at least 970 of 1,000 | 264 |

The cause is the plan, not the transcription. The plan left out a language only below 3 scored pages.
`GC2a` has 4 language A pages (2 in `IT2a`). With 4 pages rho is often exactly 1 or -1, where Fisher's
z is about 19, so that group swamps the pooled value. In 16% of permutations the 4 pages kept their
observed order ([gc2a_forecast_why.json](gc2a_forecast_why.json)). A higher minimum, or weights of
`n - 3`, would likely avoid this. Neither was tried, and `GC2a`'s scores were not read.

This does not touch `IT2a`, whose A group was already left out.

## What the result does not show

* The planted link was strong: the median planted rho was .80. The forecast says nothing about the
  power for a weak link. The deciding rho would have had to leave .13 to .43 to reach p < .05.
* Words per full line is not letter size. It also moves with the width of the writing block, with
  unmarked drawings and with word length.
* It does not say the run-length lean is a state of the writer. It says this measure of page size does
  not explain it beyond section.
* Within a section, size may vary too little to matter. Sections carry much of the spread.

## Where the plan fell short

* The 3-page minimum above.
* 109 `IT2a` pages have a cell. 53 are below summed `V` 4 and 1 more has under 4 full lines, which
  leaves 55, 2 of them language A. The issue's floor leaves the test with half the pages.
* `scripts/t1686_repeat.sh` first ran `GC2a`'s control and score too. After the forecast failed it was
  cut to `GC2a`'s sizes and forecast, before its first run.

## Commands

`<dl>` is `~/Source/voynich-log/dl`. All under `nice -n 10`, at most 2 processes.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1686.py check` | 0 |
| `bash scripts/t1686_phase.sh sizes <dl>` | 0 |
| `python3.14 -B -s scripts/t1686_t1630check.py` (206 full-line counts, 125 word totals, 0 differences) | 0 |
| `bash scripts/t1686_phase.sh forecast <dl>` | 0 |
| `python3.14 -B -s scripts/t1686.py control IT2a <dl>` | 0 |
| `python3.14 -B -s scripts/t1686.py control GC2a <dl>` (refused: forecast failed) | 1 |
| `python3.14 -B -s scripts/t1686_gc2a_why.py <dl>` | 0 |
| `python3.14 -B -s scripts/t1686.py score IT2a <dl>` | 0 |
| `python3.14 -B -s scripts/t1686_graph.py` | 0 |
| `bash scripts/t1686_repeat.sh <dl> <scratch>` | 0 |

The repeat remade every output under `PYTHONHASHSEED` 0 to 4: 0 differences by `cmp`. `GC2a` was
remade up to its forecast.

Plan, sizes, forecast, control and score were each committed and pushed in that order. No solver is
run.
