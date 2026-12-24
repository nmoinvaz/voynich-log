# T1729: does the shared stroke lean hold on the words all three transcriptions read alike?

**Verdict: control-failed.** The consensus tokens are too few to test the lean. A planted shared lean
of ±.6 log-odds passes in 363 of 1,000 copies, against a bar of 970. The manuscript was not scored,
so the question is still open and the value on consensus tokens is unseen.

Issue #1335. Method and rule: [plan.md](plan.md), pushed before anything was counted. No decoding.

## Deciding values

| Step | Value | Bar | Result |
|---|---|---|---|
| Calibration: independent-twin copies with p < .01 | 0 of 20 | at most 1 | pass |
| Forecast: shared ±.6 copies with p < .01 | 363 of 1,000 | at least 970 | **fail** |
| Positive control | not run | at least 18 of 20 | |
| Mean product on consensus tokens, p | not computed | < .01 supported, > .05 refuted | |

In the forecast, 328 of the 1,000 copies give p > .05. A real shared lean of that size would read as
"refuted" about a third of the time.

## Why so little is left

The loss is in word breaks, not in spelling. A line counts only if all three files split it into the
same number of words, and 1,823 of 3,833 lines do. On those lines 2,509 of 2,613 twin tokens (96%)
are read alike.

| Lines of `IT2a` | `ZL3b` | `GC2a` |
|---|---|---|
| different word count | 1,103 | 1,700 |
| locus absent | 12 | 11 |

| File | Paragraph lines | Mid-line twin tokens | Agrees with `IT2a`'s twin token | Share kept |
|---|---|---|---|---|
| `IT2a` | 3,833 | 5,987 | | 41.9% |
| `ZL3b` | 3,897 | 6,129 | 2,549 | 40.9% |
| `GC2a` | 3,890 | 6,489 | 2,545 | 38.7% |

"Agrees" is counted on lines aligned in all three. "Share kept" is the 2,509 consensus tokens over the
file's own twin tokens, by `IT2a`'s twin list.

| `IT2a` twin tokens | Count |
|---|---|
| all | 5,987 |
| on unaligned lines | 3,374 |
| on aligned lines, a witness differs | 104 |
| consensus | 2,509 |

| Design | T1712 | Consensus |
|---|---|---|
| Cells | 323 | 65 |
| Twin pairs on a page | 574 | 38 |
| of them `e` / `i` | | 35 / 3 |

All 38 pairs are in Currier B, on 13 pages.

## Not run

The plan stops at the first missed gate. So there is no positive control, no score, and none of the
values that do not decide (disagreeing tokens, all tokens, `e` and `i` apart). The share of tokens kept
is above.

## Commands

Python 3.14, standard library, one process at `nice -n 10`.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1729.py check` | 0 |
| `bash scripts/t1729_phase.sh align <dl>` | 0 |
| `bash scripts/t1729_phase.sh calibration <dl>` | 0 |
| `bash scripts/t1729_phase.sh forecast <dl>` | 0 |
| `bash scripts/t1729_repeat.sh <dl> <scratch>` | 0 |

The repeat remade the three output files under hash seeds 1 to 4. All 12 comparisons with the seed-0
files are byte-identical.

## What the plan got wrong or left out

* The task message asks for the positive control first. The plan runs it third, after calibration and
  forecast, and stops at the first miss, so it never ran. The forecast uses the same plant on the same
  design.
* The inputs table leaves out files that are also read and hashed: `results/t1679/cells_*.json`,
  `scripts/t442_ivtff.py` and `t442_load.py`.
* The repeat script was changed after the forecast, to skip phases that never ran.

## What a later test would need

Matching words within a line, instead of requiring equal word counts, would keep tokens on lines that
differ by one break. That is a different rule and needs its own plan. It can still be run blind.

## Files

| File | Holds |
|---|---|
| `alignment.json` | lines aligned, tokens kept, consensus cells |
| `calibration_IT2a.json` | 20 independent-twin copies |
| `forecast_IT2a.json` | power from counts alone |
