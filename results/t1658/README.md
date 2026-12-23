# T1658: recount of T1652, the sh-then-q link at a fixed place on the line

**Verdict: supported.** T1652 reproduces: in IT2a the gap is +14.12 points with place held fixed against
+14.17 without. All 11 deciding rows match once two steps take the reviewed code's convention. Rules and
tolerances: [plan.md](plan.md).

## Deciding rows (IT2a)

| Row | Quantity | T1652 | Recount | Match |
|---|---|---:|---:|---|
| D1 | twin pairs | 18 | 18 | yes |
| D2 | tokens sh / ch | 1,799 / 2,555 | 1,799 / 2,555 | yes |
| D3 | q after sh / ch | 626 / 527 | 626 / 527 | yes |
| D4 | unstratified / stratified gap | +14.17 / +14.12 | +14.17 / +14.12 | yes |
| D5 | share | 0.997 | 0.997 | yes |
| D6 | p, 10,000 permutations | .0001 | .0001 | yes |
| D7 | planted copies passing (gate 18) | 20 of 20 | 20 of 20 | yes |
| D8 | forecast share passing | .963 | .963 | yes |
| D9 | Currier A tokens, gap | 551 / 925, +8.97 | 551 / 925, +8.97 | yes |
| D10 | Currier B tokens, gap | 1,224 / 1,604, +14.64 | 1,224 / 1,604, +14.64 | yes |
| D11 | call | supported | supported | yes |

[checks.csv](checks.csv) has 67 rows under the adopted conventions, and none fails. The same file lists the
19 rows that fail under the blind conventions, each with the target's and the recount's file and line.

## Unstated steps

"Unstated" means not in the files the issue lists. Effects are in [toggles.csv](toggles.csv).

| Step | Blind choice | Convention taken from the code | Effect of the blind choice |
|---|---|---|---|
| Twin pair | any one `ch` in the word written `sh` | a word starting `ch` and the same word with `sh` | 19 pairs, 1,836 / 2,653 tokens, gap +13.69 |
| Forecast formula | gap .08 (1 - q share), one SD | per-cell expected excess, with separate copy and null SD | .984, not .963 |
| Corrected unstratified gap | not computed blind | subtract the mean of a null that ignores place | 10.09, not 11.54, with the stratum null |
| By-fifth table | unstratified gap in the fifth | stratified gap in the fifth | +15.65, not +16.01, in fifth 1 |
| White space inside a line | splits words | skipped | none |
| `fRos` and other non-r/v pages | kept | kept | none |
| Draws of the copies, their nulls and the main null | own | not adopted | within tolerance |

- The twin rule is written down, in `results/t1600/plan.md`. T1652's plan says "T1607's ch/sh pairs" and
  T1607's plan defers to T1600's. That file is not on the issue's list.
- `forecast.md` names the two SDs but gives no formula. Both values clear the .95 bar.
- D8 is therefore a match of copied algebra. It is not independent support for the formula.
- The planted copies support the control without the formula: 20 of 20 pass.

## Not deciding

| Quantity | T1652 | Recount |
|---|---:|---:|
| Null mean, IT2a / GC2a | +3.77 / +4.31 | +3.77 / +4.32 |
| Corrected gaps, IT2a (unstratified / stratified / share) | +11.54 / +10.35 / 0.897 | +11.54 / +10.35 / 0.897 |
| Corrected gaps, GC2a | +10.79 / +9.88 / .915 | +10.77 / +9.86 / .915 |
| Planted gap / gap needed, IT2a | 5.36 / 3.01 | 5.36 / 3.01 |
| Mean gap of a planted copy, IT2a | +9.63 | +9.21 |
| Strata with a positive gap, IT2a | 10 of 10 | 10 of 10 |
| GC2a unstratified / stratified gap | +14.18 / +14.18 | +14.18 / +14.18 |
| GC2a planted copies passing | 19 of 20 | 18 of 20 |

The ten by-fifth values and the Currier rows match too. The draw-based values differ within 4 standard
errors. GC2a's control sits exactly on its gate of 18 under the recount's draws. GC2a is exploratory, so
nothing turns on it.

## How independent

- [blind/recount.json](blind/recount.json) and its script were pushed at 1c741fcf before any T1652, T619,
  T1607, T1600 or T442 script was opened.
- Every target value was known from the report and plan when the blind choices were made.
- I wrote T1615 and T1640 (down-page drift, their own twins). Neither bears on the q-next link.
- Handover notes from earlier sessions named some `t442_ivtff` reader conventions.
- Read after the blind push: T1652's scripts, `t1600.py`, `t442_ivtff.py`, `t442_load.py`, T1652's
  `forecast.md`, `control.md` and `score.json` head, and T1600's plan.
- The judged script is its own code and imports none of them.
- With `--set twin=one --set forecast=blind --set space=split --set bingap=unstrat` it gives back every
  value in the blind file.

## Limits

- This checks the computation. It does not test what makes the link.
- IT2a and GC2a transcribe the same pages. No reading of any word is implied.
- In plan.md, "T1619" means T619. T1652 has no task row on the refs read.

## Commands

From the repository root, Python 3.10 standard library, one process, below-normal priority. `<dl>` is the
download folder.

| Command | Exit |
|---|---:|
| `py -3.10 -B -s scripts/t1658_recount.py <dl> results/t1658` | 0 |
| `py -3.10 -B -s scripts/t1658_toggles.py <dl> results/t1658` | 0 |
| `py -3.10 -B -s scripts/t1658_compare.py results/t1658 results/t1658/blind/recount.json` | 0 |

All three were rerun under `PYTHONHASHSEED` 0 to 4 into a scratch folder. Every output is byte-identical
to the committed file.
