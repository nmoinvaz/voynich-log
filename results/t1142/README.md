# T1142: independent recount of T430 (issue #745)

**Verdict: supported.** Under T430's parse conventions the pair counts are exact, and glyph excess
MI, class share and p match in all four rows. Both partitions come out undecided, as F485 says.

One reading of the issue's rule gives a different answer. The ZL glyph excess MI is .1385 here and
.1384 in `t430.md`, so "MI matches to 4 decimals" fails taken by the letter
(`results/t430/t430.md:18` and `:20`). The gap is from the random draws:

- With T430's seed 430, my code gives its values exactly: excess .1384 and .1279, S .299, .339,
  .532 and .555 (`seed.csv`).
- Over 40 other seeds the ZL excess averages .13851 and prints as .1384 in only 20% of them
  (IT2a prints as .1279 in 38%).

The plan, pushed before any count, judges this value at 3 Monte Carlo SE. The coordinator decides
whether that reading stands.

## Results under T430's conventions

"Mine" pools 40 reseeded runs of 50 permutations and 1,000 partitions each. Tolerances are in
`checks.csv`.

| Row | Pairs | Excess MI (T430 / mine) | S | p | Random median | Random 99.5th |
|---|---:|---|---|---|---|---|
| pen, ZL | 29,183 | .1384 / .1385 | .299 / .299 | .029 / .027 | .068 / .066 | .367 / .378 |
| pen, IT2a | 28,868 | .1279 / .1279 | .339 / .339 | .019 / .023 | .063 / .070 | .418 / .412 |
| Stolfi, ZL | 29,183 | .1384 / .1385 | .532 / .532 | .040 / .040 | .271 / .270 | .655 / .631 |
| Stolfi, IT2a | 28,868 | .1279 / .1279 | .555 / .555 | .044 / .042 | .274 / .277 | .658 / .660 |

## Unstated steps

Each row changes one convention from T430's (10 runs; `unstated.csv`, row 2 from `seed.csv`).
Pairs are the change from 29,183 and 28,868. Values are ZL / IT2a.

| # | T430's convention | Alternative | Pairs | Excess MI | Pen S | Stolfi S |
|---|---|---|---|---|---|---|
| 0 | as reviewed | none | 0 / 0 | .1385 / .1279 | .299 / .339 | .532 / .555 |
| 1 | a word with any non a-z mark (`'`, `?`, `@nnn;`) is dropped and its neighbors pair | keep the word (my blind default) | +161 / +44 | .1391 / .1278 | .297 / .338 | .531 / .555 |
| 2 | same | drop it and pair nothing across it | -154 / -37 | .1399 / .1281 | .298 / .339 | .532 / .556 |
| 3 | `,` splits words | join | -2386 / 0 | .1139 / .1279 | .377 / .339 | .603 / .555 |
| 4 | no pair across `<->` | cross | +715 / +751 | .1342 / .1236 | .296 / .337 | .532 / .555 |
| 5 | pages with `$L=A` or `B` | all pages | +435 / +420 | .1376 / .1269 | .297 / .337 | .530 / .553 |
| 6 | `P` loci | all loci | +210 / +212 | .1385 / .1281 | .298 / .338 | .531 / .554 |
| 7 | `f<n>r`, `f<n>v` pages | any page name | +26 / 0 | .1386 / .1279 | .298 / .339 | .532 / .555 |
| 8 | `<~>` is removed, not a gap | gap | 0 / 0 | unchanged | unchanged | unchanged |
| 9 | strata are (page, last kept word of line) | page only | 0 / 0 | .1386 / .1280 | .299 / .339 | .532 / .555 |
| 10 | p = (k+1)/1001 | k/1000 | | | | |
| 11 | 99.5th is the 996th of 1,000 sorted shares | interpolate | | | | |

Row 9 is stated by T430; it is listed because "last" turns on row 1. Row 10 lowers p by at most
.001. Row 11 touches only the reported 99.5th. Not varied: `[a:b]` takes the first reading, braces
are dropped, and `cth ckh cph cfh ch sh` are single glyphs.

**Row 2 is a departure from T430's text.** Its pairs are called in-line spaces, but 154 ZL and 37
IT2a pairs join two words that are not neighbors. Removing them raises the ZL excess to .1399 and
moves no share by more than .001. I did not recompute p without them.

The stated class lists agree with "seen >= 40 times in ZL" only under row 1's drop: with the words
kept, entry `c` reaches 60 (`blind/glyphs.csv`).

## How independent

- `plan.md` (0d5750a7) and the blind counts (264c42a6) were pushed before I read any T430 script.
- The blind defaults drew on my memory of T328's parser from earlier recounts. They missed its
  a-z filter, which is the whole pair-count gap.
- The blind run failed 8 of the verdict checks (`blind/checks.csv`): four pair counts, two ZL
  excess values and two pen shares. Medians, 99.5th and p matched.
- Rows 1, 8, 10 and 11 were fitted from `t430_stroke_junction.py` and `t328_gap_junction.py`, so
  the exact counts are not independent evidence for those choices.
- Not recomputed: the synthetic controls and the exploratory greedy merging.

## Run

Python 3.10.0 standard library, one process, below-normal priority. Every command exited 0, and a
second run of each was byte-identical. `DL` is `voynich-log/dl/ivtff`.

```sh
python -I -B scripts/t1142_recount.py DL results/t1142/blind
python -I -B scripts/t1142_recount.py DL results/t1142/reviewed --reviewed
python -I -B scripts/t1142_compare.py results/t1142/reviewed results/t1142/checks.csv
python -I -B scripts/t1142_toggles.py DL results/t1142/unstated.csv
python -I -B scripts/t1142_seed.py DL results/t1142/seed.csv
```

`t1142_recount.py` gained its convention switches after the blind run. Its output without them is
still byte-identical to `blind/`.
