# T1347 · Recount of T754

**Verdict: refuted** by the rule fixed in `plan.md`. 126 of 128 checks pass, 2 fail.

T754's arithmetic is right: a rewrite of its conventions with its seeds gives every value in
`tables.md` and every random-join mean to the printed digit (`replay.json`). The failures
appear when the draws are fresh.

## Failing checks

| Check | T754 | Recount | Tolerance |
|---|---|---|---|
| call | mixed | readers' choice | exact |
| F850 ZL random-join mean change, same-glyph z | 1.06 | 1.407 | 0.296 |

- **Call.** On the means of 10 runs both readings' same-glyph halves shrink by more than 2 SE
  (ZL +2.39, GC2a +2.06), which the rule calls readers' choice. Of the 10 runs, 6 give readers'
  choice and 4 give mixed. Run 0 is a concrete case: ZL +2.02, GC2a +2.03.
- **Random-join mean.** The preset tolerance is too tight and is left as it is. It took the
  target's error from the spread of the 20 copies alone, but the mean also subtracts one as-read
  z from 200 draws. The level of the 20 copies agrees; T754's as-read ZL same-glyph z (-6.77)
  sits 2 SD above the recount's mean (-7.09). With that noise added the tolerance would be about
  0.71 (exploratory).

The other values pass, with wide tolerances for the paired SEs and the ratios built on them.

## Exploratory: the paired SE is mostly redraw noise

Written after the counts (`t1347_exploratory.py`, `exploratory.json`). Each jackknife replicate
in T754 redraws its 200 permutations, so the SE holds Monte Carlo noise as well as page-to-page
spread. With 1000 draws shared by all replicates:

| Reading | Half | Change | Paired SE | Change/SE | T754 SE |
|---|---|---|---|---|---|
| ZL | MI z | -15.55 | 2.62 | -5.94 | 18.40 |
| ZL | same-glyph z | +2.91 | 0.27 | +10.97 | 1.43 |
| GC2a | MI z | -14.39 | 3.27 | -4.40 | 17.17 |
| GC2a | same-glyph z | +2.96 | 0.35 | +8.39 | 1.77 |

Under this SE both halves shrink by more than 2 SE in both readings (readers' choice), and the
random-join copies fall within 1 SE in 0 of 20 cases in all four cells, so T754's gate would
fail and its rule would say untestable. Random joins still move the z values by 0.34 to 0.63
as much as the real joins. T754's gate pass and its call both rest on the noise.

## Blind first pass

Own natural readings, pushed before reading any code (`blind.json`): a within-line shuffle of
all words and a one-page jackknife. It does not match T754 (ZL pooled MI z 114.5 against 67.8,
inventory differs) and already showed ratios above 2 in all four cells.

## What ran

All from the worktree root, `nice -n 10 python3.14 -I -B`, exit 0. `DATA` is
`~/Source/voynich-log/dl/ivtff`, `TABLE` is `results/t442/t442b_tables.json`.

| Command | Exit | Two runs identical |
|---|---|---|
| `scripts/t1347_recount.py --data DATA --out blind.json` | 0 | yes |
| `scripts/t1347_convention.py replay --data DATA --table TABLE --out replay.json` | 0 | one run |
| `scripts/t1347_convention.py own --data DATA --table TABLE --out own.json` | 0 | yes |
| `scripts/t1347_effects.py --data DATA --table TABLE --out effects.json` | 0 | yes |
| `scripts/t1347_exploratory.py --data DATA --table TABLE --out exploratory.json` | 0 | yes |
| `scripts/t1347_compare.py results/t1347/own.json` | 0 | yes |

Each draw-based value is the mean of 10 fresh runs of 200 draws, with the run-to-run SD as the
target's draw error. For the random-join shares the errors are propagated from the two means.

Unstated steps and their effects are in `unstated.csv`.

## Slips in T754's files

1. `results/t754/README.md:27`: the as-read observed-over-expected range is 0.72 to 0.80, not
   0.73 to 0.80 (GC2a A is 0.7243).
2. F850: random joins move item 2 by 0.42 to 0.67 as much as real joins, not "half to two
   thirds" (already noted in F850's caveat).
3. `results/t754/fixture_--mutate=*.log`, lines 2, 5 and 8 of all four: committed home-folder
   paths.

The fixture and gate were out of scope; the gate is mentioned only where the SE bears on it.
