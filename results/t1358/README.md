# T1358: independent recount of T171

**Verdict: supported.** All 16 deciding rows pass under the reviewed code's convention, spot counts
match exactly, and the printed shares follow from the curve. A replay with T171's seeds, in this
recount's own code, gives every printed number to 1e-12.

| Value | T171 | Recount (40 seeds) | sd | Tolerance |
|---|---:|---:|---:|---:|
| curve r at 0% | -.02 | -.003 | .020 | .085 |
| curve r at 10% | .01 | .028 | .021 | .088 |
| curve r at 25% | .13 | .114 | .030 | .127 |
| curve r at 50% | .35 | .334 | .038 | .159 |
| curve r at 75% | .64 | .612 | .040 | .169 |
| curve r at 100% | 1.06 | 1.003 | .048 | .201 |
| comma r | .27 | .274 | .002 | .013 |
| one-only r | .27 | .261 | .004 | .021 |
| comma share | 42% | 43.4% | 3.9 | 16.2 |
| bootstrap low | 42% | 43.5% | 3.9 | 16.1 |
| bootstrap high | 47% | 50.3% | 3.5 | 14.8 |
| one-only share | 41% | 41.9% | 3.7 | 15.5 |
| comma spots | 2,420 | 2,420 | | exact |
| one-only spots | 796 | 796 | | exact |

The share tolerances are wide, because the sd includes where the 1,500 Latin marks fall. The share
rows alone are a weak test. The replay is the tight one.

## First pass

Counted under plan.md before T171's code was read (first/): 12 of 16 deciding rows passed. The
failures were comma spots (2,735), one-only spots (833), comma r (.215) and one-only r (.218).

## Unstated steps

Effect is the change when that step alone goes back to the first-pass choice (10 seeds,
unstated.csv). "pt" is a percentage point.

| # | Reviewed code | First pass | Effect |
|---:|---|---|---|
| 1 | paragraph loci on numbered pages only | every locus | spots +281 comma, +49 one-only |
| 2 | `<->` is a clear space | it breaks the line | one-only spots -16 |
| 3 | ch, sh, cth, ckh, cph, cfh are one glyph | EVA letters | comma r -.054, one-only r -.049, shares -6 pt |
| 4 | a word with any non a-z is dropped; T165 skips its line | only the glyph is dropped | spots +31 comma, +4 one-only |
| 5 | T165 "clear in both" counts commas | `.` in both | one-only r +.010, share +1.2 pt |
| 6 | Latin is the first 40,000 Vulgate words, across verses | whole Vulgate, by verse | curve r up to .016 |
| 7 | Latin space and within pools keep the marked spots | removed | curve r up to .003 |
| 8 | one mark sample, nested across shares | new sample per share | curve r up to .017 |
| 9 | one space and within draw for all shares | one per share | curve r up to .003 |
| 10 | each excess averages 5 shuffles | 1 shuffle | curve r up to .003 |
| 11 | bootstrap replicate averages 3 draws | 1 draw | bounds up to .3 pt |
| 12 | bootstrap share outside the curve is dropped | clamped | none |
| 13 | reads .2746 and .2651, typed in from T164 and T165 | reads its own r | 5th decimal of the shares |

Step 3 carries the result. With EVA letters the comma share is about 36%, not 42%.

## Caveats on F173

* The bootstrap resamples only the comma pairs, with replacement. Repeated pairs raise MI, so on
  average 19.5 of 20 replicates have r above the point estimate (19 of 20 with T171's seeds).
  "42-47%" is not an interval around 42%.
* Across seeds the comma share has an sd of 3.9 pt and the one-only share 3.7 pt. The reported range
  leaves the curve's noise out.

## Text slips

* scripts/t170_176.py:49: "r 0.27", .2746 and .2651 are typed into the print, not computed.
* results/t170_176.md:22: reading r .27 off the printed table gives 41%, not 42%. The 42% comes
  from the unrounded .2746.
* scripts/t162_169.py:119: the T165 task row says "clear space in both", but the code also counts an
  uncertain space. The effect is row 5 and does not move the verdict.

## Departures from the plan

* The plan asked each share to follow from the unrounded T164 and T165 r to 1e-12. It misses by
  .000026 (commas) and .000047 (one-only), because of step 13. #961 counts a share read off the
  curve as draw-based, so those two rows do not decide. The whole-percent rows do.
* The "Latin spots" row in checks.csv is a setting taken from the report, not a count.
* Run on the Mac mini with python3.14. #961 names surface-laptop-4 and 3.10.

## Independence

T171's code, T164's and T165's code and their imports were opened only after first/ was pushed.
Before that, the same runner had read t156_161.py, t130_133.py `zl_lines` and vx.py during T1351,
and saw today notes from earlier tasks on the reader conventions of `zl_lines` and
`t328_gap_junction.lines`. None of T171's code was remembered. The first pass did not use those
conventions.

## Commands

From the repository root, each at `nice -n 10` with `python3.14 -I -B`. `DL` is
~/Source/voynich-log/dl. Every command exited 0.

```
python3.14 -I -B scripts/t1358_recount.py DL results/t1358/first/values.json
python3.14 -I -B scripts/t1358_checks.py results/t1358/first/values.json results/t1358/first/checks.csv
python3.14 -I -B scripts/t1358_reviewed.py DL results/t1358 recount
python3.14 -I -B scripts/t1358_reviewed.py DL results/t1358 replay
python3.14 -I -B scripts/t1358_reviewed.py DL results/t1358 effects
python3.14 -I -B scripts/t1358_checks.py results/t1358/values.json results/t1358/checks.csv results/t1358/replay.json
```

The .log files are each command's output. The first pass, the judged recount, the replay and the
effects were each run twice and compared equal with `cmp`. The judged three take about 3 minutes.
