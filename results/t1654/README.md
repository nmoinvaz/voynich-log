# T1654: room against ink on GC2a

Issue #1257. Plan: `plan.md` (committed at e75f4162, before any GC2a value). Measure only.

## Verdict

**supported by the fixed rule, and not informative.** Pooled over ch/sh, o/qo and t/k, the room-minus-ink
statistic S is above 0 in 1,000 of 1,000 line bootstraps (bar: above 950). But all 120 shuffled copies of GC2a
with no position effect also score 1,000 of 1,000 (pooled), so the rule cannot tell the line's end from line
and word length. Against that shuffled baseline GC2a is level: S 0.0453 against a baseline mean of 0.0438,
and 539 of 1,000 bootstraps above the baseline (50% is level). The data do not say the line's end sets the
choice.

## Deciding values against their bars

| Value | Bar | Result | Pass |
|---|---|---|---|
| Power forecast, room arm | at least 97 of 100 copies reach the bar | 100 of 100 | yes |
| Power forecast, ink arm | at least 97 of 100 | 100 of 100 | yes |
| Positive control, room-only plant | share above 950 in at least 18 of 20 | 20 of 20 | yes |
| Positive control, ink-only plant | share below 50 in at least 18 of 20 | 20 of 20 | yes |
| GC2a class size, undefined bootstraps | every class at least 200; undefined at most 50 | smallest class 2,720; undefined 0 | yes |
| GC2a pooled share of S above 0 | above 950 supported; below 50 refuted | **1,000** | supported |

Planted copies reached S 0.060 to 0.128 (room arm) and -0.125 to -0.073 (ink arm).

## GC2a, per pair (deciding population: loci `@+=*`, at least 3 words)

| Pair | nA | nB | z_ink | z_room | room - ink | 95% interval | Share |
|---|---|---|---|---|---|---|---|
| ch/sh | 5,075 | 2,720 | 0.180 | 0.248 | 0.068 | 0.017 to 0.126 | 994 |
| o/qo | 5,790 | 4,305 | 0.085 | 0.086 | 0.001 | -0.043 to 0.045 | 518 |
| t/k | 4,475 | 7,964 | 0.157 | 0.224 | 0.067 | 0.022 to 0.109 | 1,000 |
| pooled | 15,340 | 14,989 | | | 0.045 | 0.018 to 0.072 | 1,000 |

## Baseline reading (reported; not the issue's rule)

Inside one line, ink + room = line glyphs - word glyphs. So if A words are longer, or sit on longer lines,
than B words, room - ink is above 0 with no position effect. The 100 unplanted within-line shuffles of the
forecast (first and last word fixed) and the 20 of the control show it.

| | Shuffled copies (120) | GC2a |
|---|---|---|
| Pooled S | 0.0434 to 0.0442 (100 copies) | 0.0453 |
| Pooled share above 0 | 1,000 in all 120 | 1,000 |
| ch/sh share | 994 to 997 | 994 |
| o/qo share | 491 to 526 | 518 |
| t/k share | 998 to 999 | 1,000 |

| Pair | Baseline mean room - ink | GC2a | Bootstraps above baseline |
|---|---|---|---|
| ch/sh | 0.0689 | 0.0682 | 500 |
| o/qo | 0.0012 | 0.0013 | 492 |
| t/k | 0.0627 | 0.0667 | 569 |
| pooled | 0.0438 | 0.0453 | 539 |

Zero of the 100 unplanted copies have S at or above GC2a's, but the spread of the copies (0.0434 to 0.0442) is
only the shuffle noise, not line sampling; the bootstrap rows (539 of 1,000 above baseline) carry that, and they
sit at 50%.

## Reported splits (not deciding)

| Split (pooled) | room - ink | Share | Call |
|---|---|---|---|
| Currier A | 0.116 | 1,000 | supported |
| Currier B | -0.051 | 0 | refuted |
| Ends at a drawing (locus holds a gap in ZL3b or IT2a) | 0.068 | 972 | supported |
| Ends at the margin | 0.033 | 985 | supported |
| T1607 lines (`@+`, at least 4 words) | 0.040 | 998 | supported |
| `!` words kept | 0.045 | 999 | supported |

Currier A and B go in opposite directions, so the pooled value hides a split: in A, ch/sh and t/k lead by room
and o/qo leads by ink (share 4); in B, t/k leads by ink (share 0). `score_splits.csv` has every pair. The
shuffled baseline was not computed per split, so these shares carry the same composition caveat.

IT2a, exploratory: pooled S 0.0540, share 999; its Currier A and B split matches GC2a's in sign (A 1,000, B 0).
T1610 had room ahead of ink only for ch/sh on IT2a; here the pooled value is above 0, which the baseline
explains.

## What the plan got wrong

The issue's rule scores "S above 0". The plan kept it, and listed in Limits that a shuffle can already give S
above 0. The control shows how much: the plant was calibrated to ZL3b's z, and the room arm passes. But the
unplanted copies also pass, 120 of 120, so a "supported" share does not separate the line's end from line and
word length. Two readings:

- Fixed rule: supported (1,000 of 1,000). Bars not changed.
- Baseline reading: GC2a equals the shuffled baseline (539 of 1,000 above it, per pair 500, 492, 569). No
  evidence for either variable beyond the composition.

I did not add a negative control to the gate, because the plan fixed the gate before seeing this. A follow-up
would test room against ink with the composition removed (A and B matched on word length and line length, or
the baseline subtracted inside each bootstrap).

## Commands and exit codes

| Command | Exit |
|---|---|
| `t1654_run.py selftest` | 0 |
| `t1654_run.py check <dl>` (IT2a tokens and z equal T1610's, 4,032 lines) | 0 |
| `PYTHONHASHSEED=0 t1654_run.py forecast <dl> results/t1654` | 0 |
| `PYTHONHASHSEED=0 t1654_run.py control <dl> results/t1654` | 0 |
| `PYTHONHASHSEED=0 t1654_run.py score <dl> results/t1654` | not logged (see below) |
| `bash scripts/t1654_repeat.sh <dl> results/t1654 <scratch>` (all three stages under `PYTHONHASHSEED=1`, 11 files compared with `cmp`) | all 11 identical |
| `bash scripts/t1654_spread.sh <dl> results/t1654 <scratch>` (score under `PYTHONHASHSEED=0,2,3,4`, 6 files each) | each score exit 0, all identical |

The committed score outputs were written before the exit code was captured (a quoting slip in the launch
line dropped it). The seed 0 re-run in the spread exits 0 and its six files are byte-identical to the
committed ones.

Misses that were fixed before any value was judged:

- The first forecast launch exited 1 reading `zl3b_z.csv` (the checkout had CRLF line ends). It scored
  nothing. Fixed in 310c4901.
- The first spread launch exited 1 because it did not copy `forecast.txt` and `control.txt`, which the score
  gate reads. Fixed in 12383af9.

Time per stage on the shared laptop: forecast about 20 min, control about 4 min, score about 3 min.

## Files

`plan.md`, `zl3b_z.csv` (T1610's, unchanged), `calib.csv`, `forecast_copies.csv`, `forecast.txt`,
`control_copies.csv`, `control.txt`, `score.csv`, `score_splits.csv`, `score_variants.csv`,
`score_it2a.csv`, `score_baseline.csv`, `verdict.txt`; `scripts/t1654_run.py`, `t1654_repeat.sh`,
`t1654_spread.sh`.
