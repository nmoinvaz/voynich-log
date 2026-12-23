# T1664 · Paragraph fraction and glyphs written

**Mixed.** Both GC2a intervals exclude zero. At a fixed glyph count,
the pooled first-form estimate rises with paragraph fraction.
At a fixed fraction, it falls with the number of glyphs already
written. The rule requires exactly one interval to exclude zero
to favor either explanation. These slopes cannot tell us whether
a scribe knew the paragraph length.

| Reading | Rows | Line position | Paragraph fraction | Amount written |
|---|---:|---|---|---|
| GC2a (deciding) | 13028 | +.14428 [+.10808, +.17820] | +.18807 [+.14749, +.22843] | −.07548 [−.09155, −.05900] |
| IT2a (exploratory) | 12521 | +.14321 [+.10936, +.17608] | +.15407 [+.10657, +.20300] | −.05361 [−.07411, −.03487] |

These are joint slopes with 95% paragraph bootstrap intervals.
Each outcome is the first-form indicator minus its mean within
the twin. The fit includes class intercepts and line position.
Fraction uses all glyphs in that paragraph as denominator. Amount
uses the reading's median paragraph length and stops at three
median lengths. Both count glyphs strictly before the word.

## Sample and exposure

I read T1642's code during T1648 after committing my blind pass.
I knew the relative slope, the effect of excluding first lines,
the opposite t/k direction and T1659's reset result. These readings
share manuscript pages. IT2a gives a transcription check.

The [plan](plan.md) records the coordinator's clarification before
any fit. Only ch/sh, o/qo and t/k enter, with the first member
positive as in T1642. The twelve T1633 classes had no direction
fixed in advance. Assigning arbitrary signs could cancel slopes
in the pooled fit. I had seen their class report.

| Reading | Pages | Eligible paragraphs | Median glyphs | Inner words | Distinct twin slots | Memberships |
|---|---:|---:|---:|---:|---:|---:|
| GC2a | 158 | 637 | 177 | 23418 | 9096 | 13028 |
| IT2a | 159 | 620 | 179 | 22366 | 8468 | 12521 |

A slot can belong to several twins. [Counts](counts.csv),
[paragraph lengths](paragraphs.csv), [groups](groups.csv) and
[twin counts](twins.csv) were frozen at b056f90f. The [forecast](power.csv)
and final plan were pushed at 53459597 before fitting. Both
[controls](controls.csv) and their [gate](gate.csv) were committed
at 8de6b9f7 and [reported before scoring](https://github.com/nmoinvaz/voynich-log/issues/1267#issuecomment-8007478208).

## Gates and limits of the controls

Each arm plants +.08 in one predictor alone. The forecast used
the design and twin totals. The control counts intervals excluding
zero on that predictor. The other interval has no vote.

| GC2a plant | Forecast | Minimum | Own exclusions | Minimum | Other exclusions | Mean fraction slope | Mean amount slope |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fraction | .98678 | .97 | 20/20 | 18/20 | 20/20 | +.180224 | −.064072 |
| Amount | ≈1 | .97 | 18/20 | 18/20 | 20/20 | +.100022 | +.024303 |

Both gates passed. **Every copy also excluded zero on the
unplanted predictor.** The plan underestimated how much structure
would survive the shuffle. The design forecast assumes a zero
baseline and ignores dependence within paragraphs and shared
words. It cannot predict this spill.

I checked the [same copies before planting](baseline.csv) after
seeing the control results. These are means across copies.
The changes subtract the pre-plant fit from the planted fit.
A direct sum over rows reproduced the planted slopes to within
9 × 10⁻¹⁵.

| Arm | Fraction before | Amount before | Fraction change | Amount change |
|---|---:|---:|---:|---:|
| Fraction | +.107780 | −.067273 | +.072444 | +.003201 |
| Amount | +.114170 | −.068309 | −.014149 | +.092612 |

The opposing signs were already present on average before planting.
Shuffling inside paragraphs preserves which words each paragraph
contains. Before the cap, the predictors are proportional within
each paragraph. Their separation therefore depends on comparisons
across paragraph lengths, where word composition can also differ.
The controls show sensitivity to a plant but cannot reliably
identify which predictor produced a signal. This extra check did
not change the thresholds, fit or decision rule.

## Diagnostics

Only the pooled GC2a row above decides. Short includes the median.
Rows count memberships. Currier subsets omit pages outside A and B.
[Full fits](score.csv) include line slopes and class estimates
within each subset.

| Reading | Subset | Rows | Fraction [95% interval] | Amount [95% interval] |
|---|---|---:|---|---|
| GC2a | ch / sh | 3979 | +.3967 [+.3250, +.4729] | −.0994 [−.1332, −.0709] |
| GC2a | o / qo | 4816 | +.2244 [+.1352, +.2987] | −.0938 [−.1262, −.0594] |
| GC2a | t / k | 4233 | −.0612 [−.1347, +.0134] | −.0320 [−.0641, −.0005] |
| GC2a | Currier A | 2399 | +.2310 [+.1397, +.3197] | −.0400 [−.0709, +.0042] |
| GC2a | Currier B | 10607 | +.1695 [+.1278, +.2122] | −.0754 [−.0926, −.0586] |
| GC2a | short | 3706 | +.2207 [−.0064, +.4399] | −.1282 [−.3812, +.1369] |
| GC2a | long | 9322 | +.1978 [+.1489, +.2450] | −.0798 [−.0979, −.0601] |
| IT2a | ch / sh | 3686 | +.3686 [+.2867, +.4549] | −.0631 [−.0953, −.0316] |
| IT2a | o / qo | 4574 | +.1872 [+.1019, +.2743] | −.0674 [−.1027, −.0368] |
| IT2a | t / k | 4261 | −.0830 [−.1599, −.0109] | −.0280 [−.0566, +.0013] |
| IT2a | Currier A | 2221 | +.2401 [+.1417, +.3353] | −.0369 [−.0880, +.0063] |
| IT2a | Currier B | 10278 | +.1244 [+.0731, +.1788] | −.0498 [−.0724, −.0303] |
| IT2a | short | 3312 | +.3036 [+.1001, +.4953] | −.1792 [−.4099, +.0591] |
| IT2a | long | 9209 | +.1335 [+.0745, +.1951] | −.0513 [−.0768, −.0299] |

In both readings the fraction estimate is positive for ch/sh
and o/qo and negative for t/k. Both intervals exclude zero in
Currier B and in long paragraphs. The short-paragraph amount
intervals are wide and include zero.

## Reproduction

Base d0589e3c6e0b8e2e0fd786ae3b81c23a1f8a88a2. Run from the
repository root. RUN denotes the 3.14 interpreter with flags
`-I -B`, one process at niceness 10. DATA is the download root
with the two readings in `ivtff`. OUT is `results/t1664` on the
first pass and a fresh subdirectory on repeat. The count stage
checks both input digests and the GC rendering table. Use the
committed twin lists in `results/t1642/pairs.json`.

| Command | First exit | Repeat exit |
|---|---:|---:|
| `RUN scripts/t1664_counts.py DATA OUT` | 0 | 0 |
| `RUN scripts/t1664_power.py DATA OUT` | 0 | 0 |
| `RUN scripts/t1664_control.py DATA OUT` | 0 | 143 (interrupted) |
| `RUN scripts/t1664_baseline.py DATA OUT` | 0 | 0 |
| `RUN scripts/t1664_score.py DATA OUT` | 0 | 0 |

The repeat stopped during the controls when the session ended.
I restarted both arms from copy zero with the same functions,
seeds and draws, saving each completed copy separately. The
restart used `RUN - DATA OUT` with the control loop supplied on
standard input. It exited 0. All nine CSV files matched byte for
byte, with exit 0 for each comparison.

For each script, replacing both arguments with `--verify` exited
0 and `--mutate` exited 1 as intended. Source order and fixed
class order determine the draws and sums. No set iteration affects
them, so the conditional hash-seed sweep did not apply.
