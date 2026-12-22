# T820 · Could the opening-tie statistic of F764 and F777 see a tie in generated text?

**Favored.** On T666's and T683's own generators, with a planted copy of T658's seven opening pairs, the MI z that F764 and
F777 used clears their bar of 5 in at least 4 of 5 seeds from a planted rate of 10% of later line openings (5% in one case, T683 B).
The tie size the findings quote is reached at 10% to 20%, so the statistic can see a tie of the manuscript's size and the two
refutations keep their gate on this point. Exploratory, after the verdicts. Plan: [plan.md](plan.md) (with one amendment made before
any planted text), controls: [controls.md](controls.md), data: [t820.csv](t820.csv), seeds: [seeds.csv](seeds.csv), graph: [t820.svg](t820.svg).

The mechanism is a scribe who looks at the opener of the line above and, on a known fraction of lines, writes the first glyph of one
of T658's seven pairs (y above o or d; o, d or s above q; q above ch or sh), then goes on with the word as his generator spells it.
The wrapper (`scripts/t820_plant.py`) subclasses each generator's hand and changes only `open`: the generator's `open` runs first,
then the first glyph may be replaced. T666's and T683's code and the scorer (`t649_report.beside`) are imported unedited. Five seeds
(980-984), sections A and B, three generators: T666 w 0, T666 w 2, T683 before w 2 v 2. The rate is planted copies over later
line openings; only lines under a y, o, d, s or q opener (58% to 63%) can take a copy, so the per-line chance is rate over that share.
Realized rates match the target (control 2).

## Median MI z per planted rate (bar 5; 0.8 of Voynich 12.2 A, 9.3 B)

| Generator | Section | 0% | 2% | 5% | 10% | 15% | 20% | 30% | Voynich |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T666 w 0 | A | -0.2 | -0.5 | 1.3 | 4.4 | 10.0 | 15.8 | 26.4 | 15.3 |
| T666 w 0 | B | 0.3 | 1.5 | 2.2 | 7.1 | 12.8 | 19.5 | 32.1 | 11.6 |
| T666 w 2 | A | 1.7 | 1.4 | 3.4 | 7.2 | 12.6 | 17.9 | 27.1 | 15.3 |
| T666 w 2 | B | 2.5 | 3.4 | 4.9 | 10.1 | 16.4 | 21.0 | 35.0 | 11.6 |
| T683 before w 2 v 2 | A | 3.5 | 2.8 | 5.6 | 7.4 | 12.9 | 19.2 | 29.6 | 15.3 |
| T683 before w 2 v 2 | B | 4.0 | 5.5 | 6.0 | 12.3 | 18.6 | 25.2 | 34.0 | 11.6 |

## Seeds of 5 with MI z above the bar

| Generator | Section | 0% | 2% | 5% | 10% | 15% | 20% | 30% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| T666 w 0 | A | 0 | 0 | 0 | 1 | 5 | 5 | 5 |
| T666 w 0 | B | 0 | 0 | 0 | 5 | 5 | 5 | 5 |
| T666 w 2 | A | 0 | 0 | 0 | 5 | 5 | 5 | 5 |
| T666 w 2 | B | 0 | 1 | 2 | 5 | 5 | 5 | 5 |
| T683 before w 2 v 2 | A | 0 | 0 | 3 | 5 | 5 | 5 | 5 |
| T683 before w 2 v 2 | B | 1 | 3 | 4 | 5 | 5 | 5 | 5 |

## Tie size reached (pooled seven-pair O/E, target 1.41; q above ch ratio, target 1.68 A, 1.71 B)

| Generator | Section | 0% | 2% | 5% | 10% | 15% | 20% | 30% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| T666 w 0 | A | 0.96 / 0.91 | 1.07 / 1.16 | 1.18 / 1.64 | 1.35 / 1.84 | 1.48 / 1.94 | 1.51 / 2.09 | 1.70 / 1.99 |
| T666 w 0 | B | 0.99 / 0.92 | 1.09 / 1.06 | 1.14 / 1.46 | 1.24 / 1.60 | 1.35 / 1.66 | 1.46 / 1.62 | 1.54 / 1.67 |
| T666 w 2 | A | 1.12 / 1.13 | 1.23 / 1.14 | 1.34 / 1.51 | 1.42 / 1.65 | 1.50 / 1.85 | 1.58 / 1.83 | 1.71 / 1.88 |
| T666 w 2 | B | 1.17 / 1.07 | 1.18 / 1.31 | 1.24 / 1.45 | 1.36 / 1.66 | 1.43 / 1.64 | 1.48 / 1.62 | 1.60 / 1.63 |
| T683 before w 2 v 2 | A | 1.21 / 1.11 | 1.20 / 1.35 | 1.34 / 1.28 | 1.42 / 1.82 | 1.54 / 1.86 | 1.64 / 1.88 | 1.74 / 1.91 |
| T683 before w 2 v 2 | B | 1.16 / 0.63 | 1.19 / 1.38 | 1.29 / 1.50 | 1.35 / 1.62 | 1.45 / 1.60 | 1.49 / 1.72 | 1.60 / 1.64 |

Cells: seven-pair O/E / q above ch ratio, medians over five seeds. Realized planted share of later lines and the share that changed the opener are in the CSV.

## Verdict inputs

| Generator | Section | R*: seven-pair O/E reaches 1.41 | R*: q above ch reaches Voynich ratio | Smallest rate with MI z above 5 in 4 of 5 seeds | Smallest rate with MI z above 0.8 of Voynich in 4 of 5 |
|---|---|---:|---:|---:|---:|
| T666 w 0 | A | 15% | 10% | 15% | 20% |
| T666 w 0 | B | 20% | not reached | 10% | 15% |
| T666 w 2 | A | 10% | 15% | 10% | 20% |
| T666 w 2 | B | 15% | not reached | 10% | 10% |
| T683 before w 2 v 2 | A | 10% | 10% | 10% | 15% |
| T683 before w 2 v 2 | B | 15% | 20% | 5% | 10% |

Verdict by the plan's rule: **favored**.

## Reading

* The bar. At 0% the medians reproduce the findings (-0.2 to 4.0). The bar of 5 is cleared in 4 of 5 seeds at 10% in five of six
  generator and section pairs and at 5% for T683 B. The weakest pair is T666 w 0 A (1 of 5 at 10%, 5 of 5 at 15%).
* The tie size. Pooled seven-pair O/E reaches T658's 1.41 at 10% to 20% (T666 w 0: 15% A, 20% B; T666 w 2: 10% A, 15% B; T683: 10% A,
  15% B). At those rates the median MI z is 7.2 to 19.5 against the Voynich's 15.3 A and 11.6 B. All six pairs clear 5 in 5 of 5 seeds at
  their tie-size rate. q above ch needs a similar rate in A and is not reached in two B cells (its expected count is about 8
  per text, so it is noisy).
* Rates that give MI z near the Voynich's (about 20% in A, 10% to 15% in B) lift the seven-pair O/E to 1.35 to 1.64. The findings' texts
  sat at O/E 0.96 to 1.21 in the same measure. The gap in MI z is therefore a gap in the tie, not in the scorer.
* Side effect. Planting moves the line-start shares little: at 10% y, t and ch stay within about 20% of the manuscript's targets in every
  generator and section (T666 w 2 B's ch is 2.4% against 2.0%, just past it); at 20% ch rises out of the band in A (5.4% to 5.8% against 4.2%) and in B (4.0% to 4.2% against 2.0%).
  Planted openers are made-up spellings for their word (the word is not re-read), so no text is claimed to read back.

## What this does not show

* It shows the scorer sees a pair-copying tie of 10% or more. It does not show that the Voynich's tie is made this way: A's
  same-opening avoidance (O/E .39) is a different part of the tie and was not planted (F764's note).
* The planted rate counts lines the scribe copied; some copies match what the generator wrote anyway. The median share that changed the
  opener is in the CSV (`changed`) and is 7.9% to 9.0% at a planted 10%.
* One tie size definition (T658's mean of seven ratios, fixed in the plan) and one placement (the first glyph of the opener).
  Rates 15%, 20% and 30% are beyond the issue's grid and exploratory.

## Controls

| Control | Result |
|---|---|
| 1. Rate 0 wrapped = the original run records of T666 (w 0, w 2) and T683 (before, w 2, v 2), 30 of 30; MI z, q above ch and expected equal within 1e-9 (amendment 1: three values differ in the 16th digit) | pass |
| 2. Planted counts: none at 0, some at every rate above 0, realized rate within 25% of target for rates 5 and above | pass |
| 3. Wrapper at rate 0 = the generator's own class, texts, layouts, run records and beside records, 30 of 30 | pass |

## Items

| Item | Where |
|---|---|
| Wrapper: plant at the opener, after the generator's own `open` | `scripts/t820_plant.py:20-44` |
| Planting stream seeded per text, one random and one pair choice per eligible line | `scripts/t820_plant.py:31-42` |
| Generators imported: `t666_glance.Glance`, `t683_glance.Glance` | `scripts/t820_plant.py:48-52` |
| Scorer called unedited | `scripts/t820_plant.py:79` calling `scripts/t649_report.py:74-81` |
| Plant seeds from `Random(820)` | `scripts/t820_jobs.py:10-16`, `results/t820/seeds.csv` |
| Controls 1 and 3 | `scripts/t820_report.py:29-58` |
| Tie-size target 1.41 and bar 5 | `scripts/t820_report.py:13` |
| Verdict rule | `scripts/t820_report.py:89-107` |
| Rerun | `scripts/t820_jobs.py 1` or `2` then `scripts/t820_batch.sh`; `t820_report.py controls` then `report`, via `scripts/t820_run.sh` |

Run notes: scripts run with `python -P -s -B` and `PYTHONHASHSEED=0`, as T666 and T683 did, not `-I`, because those scripts assert the
environment is honored. `t459_hands.py` hardcodes `/Users/nathan/Source/voynich-research`; on this sprite a symlink to `~/v/vr` stands in for it.
The texts under `results/t820/g*_p*/` are 91 MB together.
