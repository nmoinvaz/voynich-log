# T1574: recount of T112 and T114

## Verdict

supported. All 74 deciding values match and both outcomes follow. T112 is undecided: lag 2
and mean 3-10 are inside the widened Voynich range and outside the raw one. T114 is refuted:
4 of 8 (word, q=.795) and 2 of 8 (neume, q=.633).

144 of 144 compared values match (checks.csv). Every one also equals the logged value at its
last printed digit, so no result rests on the draw-based tolerance.

This holds under the reviewed code's conventions. The reports do not define compare8's
measures, and several steps of the merge and the loaders are unstated (unstated.csv).

## Loader

The Voynich values need the repeat screen's loader, which deletes letters inside {...}. It is
still the committed one. With those letters kept, neume lag 2 (1.80) is above the widened
upper bound (1.77). T112 is still undecided then, since nothing misses by more than 25%.

## Margins

| Value at the matched q | Recount | Widened upper bound | SD over 20 merge seeds |
|---|---:|---:|---:|
| neume lag 2 | 1.802 | 1.805 | 0.005 |
| word mean 3-10 | 1.465 | 1.478 | 0.004 |

Both stayed inside in 20 of 20 other seeds.

## What ran

| Step | Command | Exit |
|---|---|---:|
| blind pass, twice, cmp equal | `nice -n 10 python3.14 -B scripts/t1574_blind.py > results/t1574/blind.csv` | 0 |
| recount | `env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1574_recount.py ~/Source/voynich-log/dl ~/Source/voynich-research results/t1574 > results/t1574/run.log` | 0 |
| second run, hash seed 1 | same, writing to <scratch>; cmp of checks.csv, values.csv, run.log | 0 |

The second argument of the recount is the research checkout that holds ZL3b-n.txt (equal to
dl/ivtff/ZL3b-n.txt) and the Timm text.

## Blind pass

The blind pass (blind.csv, committed before any reviewed file was opened) did not reproduce the
values: word q=0 lag 1 1.08 against 2.19, matched q .0001 and .567 against .795 and .633. It
read the Voynich from all loci, took chants in file order and did not end words at barlines.
It did not include compare8.

## Text notes

- results/t108.md:1 has no title line or section heading.
- Exploratory, after the results: findings.csv:110 (F109 caveat) says the repeat profile "passes"
  for Timm too. No report gives the numbers. On the Timm text with the same ratios, lag 2 is 1.31
  and mean 3-10 1.33, inside the widened range, but lag 1 is 0.89, short of 1.25. The caveat
  holds for lag 2 and lags 3-10 only.
- scripts/t109_112.py does not compute the widened bounds or the T112 call. Both were done by hand.
