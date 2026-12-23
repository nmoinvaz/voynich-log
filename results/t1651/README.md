# T1651: page variation of the vowel after ch and sh against Latin after c and s

## Verdict: mixed

The Voynich ratio of 2.946 (T1632, GC2a) is above 19 of 21 Latin ratios.
Two CREMMA manuscripts are higher, so it is not above every one.
It is well above the Latin median of 1.366, so it is not refuted either.

| Text | chi-square / df | Vowels per page |
|---|---:|---:|
| Voynich (T1632) | 2.946 | 64 |
| Vulgate, poured into the same page sizes | 2.009 | 64 |
| Pliny 20-27, poured into the same page sizes | 1.260 | 64 |

Latin pages do vary in the vowel after c or s: both poured texts are above their own
permutation 99th percentile.
The Voynich varies more than either.

The two manuscripts above the Voynich have 5 pages of 243 and 328 vowels each.
When pages really differ, chi-square / df grows with page size, so the two are not like for like.
See the second reading below.

![ratios](t1651.svg)

## Deciding values

| Step | Value | Bar | Met |
|---|---|---|---|
| Forecast: planted .10 switch above Pliny's null 99th (2,000 copies) | 97.9% | at least 95% | yes |
| Positive control: planted copies above 1.128 | 20 of 20 | at least 18 | yes |
| Supported: 2.946 above every Latin ratio | largest 7.300 | below 2.946 | no |
| Refuted: 2.946 at or below the Latin median | median 1.366 | at least 2.946 | no |

## Every Latin text

Vowel set e, a, i, o, u.
The last two columns put a against the other four and decide nothing.

| Text | ratio | df | pages | units | null 99th | p | a ratio | a null 99th |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CLM13027 | 7.300 | 16 | 5 | 1639 | 1.992 | .0001 | 6.230 | 3.308 |
| H318 | 5.673 | 16 | 5 | 1217 | 2.006 | .0001 | 2.632 | 3.313 |
| WettF0015 | 2.843 | 16 | 5 | 522 | 1.992 | .0004 | 1.233 | 3.265 |
| Arras-861 | 2.737 | 16 | 5 | 580 | 2.025 | .0004 | 5.327 | 3.277 |
| Phi_10a135 | 2.649 | 16 | 5 | 424 | 1.995 | .0004 | 2.390 | 3.302 |
| BIS-193 | 2.312 | 20 | 6 | 1097 | 1.868 | .0007 | 0.651 | 3.035 |
| LaurentianusPluteus53.08 | 2.263 | 12 | 4 | 862 | 2.192 | .0081 | 2.700 | 3.827 |
| Egerton821 | 2.217 | 12 | 4 | 223 | 2.162 | .0077 | 3.137 | 3.792 |
| Vulgate | 2.009 | 724 | 182 | 11569 | 1.126 | .0001 | 2.242 | 1.265 |
| Latin6395 | 1.387 | 8 | 3 | 769 | 2.514 | .2013 | 2.497 | 4.661 |
| UBL758 | 1.366 | 48 | 13 | 1152 | 1.537 | .0488 | 1.378 | 2.219 |
| Pliny 20-27 | 1.260 | 724 | 182 | 11569 | 1.128 | .0001 | 1.262 | 1.257 |
| LaurentianusPluteus53.09 | 1.230 | 12 | 4 | 342 | 2.122 | .2535 | 1.288 | 3.640 |
| CCCC-MSS-236 | 1.180 | 16 | 5 | 242 | 1.990 | .2800 | 1.205 | 3.246 |
| Latin8236 | 1.120 | 16 | 5 | 368 | 2.009 | .3148 | 1.834 | 3.315 |
| Mazarine915 | 1.118 | 12 | 4 | 672 | 2.180 | .3456 | 0.814 | 3.824 |
| PalLat373 | 1.061 | 16 | 5 | 492 | 2.005 | .3818 | 0.864 | 3.291 |
| LaurentianusPluteus33.31 | 0.842 | 16 | 5 | 270 | 2.000 | .6380 | 0.714 | 3.213 |
| CCCC-MSS-165 | 0.759 | 16 | 5 | 344 | 2.008 | .7442 | 0.908 | 3.243 |
| LaurentianusPluteus39.34 | 0.640 | 16 | 5 | 184 | 2.039 | .8581 | 0.425 | 3.311 |
| Latin16195 | 0.247 | 4 | 2 | 923 | 3.313 | .9085 | 0.030 | 6.674 |

Also not deciding:

| Reading | Result |
|---|---|
| CREMMA manuscripts pooled as strata (95 pages, df 304) | 2.088, null 99th 1.197 |
| Superscript letters break the pair | largest 7.326, median 1.386, still mixed |

## Second reading: page size taken out (post-hoc)

This was chosen after seeing the ratios, so it decides nothing.
For pages of n0 units, chi-square / df is about 1 + (n0 - 1) * rho.
`sizes.json` holds rho for every text.

| Text | ratio | n0 | rho |
|---|---:|---:|---:|
| Voynich | 2.946 | 63.4 | .0312 |
| Egerton821 (highest Latin) | 2.217 | 55.4 | .0224 |
| Phi_10a135 | 2.649 | 84.2 | .0198 |
| H318 | 5.673 | 239.0 | .0196 |
| CLM13027 | 7.300 | 327.2 | .0193 |
| Vulgate | 2.009 | 63.4 | .0162 |
| Pliny 20-27 | 1.260 | 63.4 | .0042 |

On rho the Voynich is above all 21 Latin texts, which would read as supported.
A manuscript of 4 to 6 pages gives a very noisy rho, and no test was run on the difference.

## Limits

- 11 of the 19 manuscript ratios are not above their own null 99th percentile.
  With so few pages, their ratios say little either way.
- Each Latin text or manuscript is one stratum, so drift between its books or hands counts
  as page variation. T1632 removes section, language and hand.
- The Latin vowel set has five members and the Voynich's four.
- `BGO-511` and `SBB_PK_Hdschr25` have no page with 20 eligible units and give no ratio.

## What the issue and the run got wrong

- The issue listed Dioscorides without footnotes as a Latin text. Its text is Greek, and
  its Latin is the apparatus in the footnotes. Without them it has no eligible unit.
  It was dropped, and the control moved to Pliny, before any ratio (`plan.md`).
- The rule compares chi-square / df across mean page sizes from 37 to 462 vowels. The plan kept it.
- The first `score` run exited 1 with an IndexError before writing or printing any ratio.
  The wrapper gave one-field stratum keys, and the T1632 scorer reads three.
  Commit `15e2d0cf` pads the keys and adds a self-test line.
  `counts.json`, `forecast.json` and `control.json` then compared byte-identical.
- Two self-test expectations were wrong on first writing. The loader was right.

## Commands

`<dl>` is `~/Source/voynich-log/dl`. Stages ran with `PYTHONHASHSEED=0` at `nice -n 10`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1651_lib.py` | 0 |
| `python3.14 -B -s scripts/t1651_run.py counts <dl> results/t1651` | 0 |
| `python3.14 -B -s scripts/t1651_run.py forecast <dl> results/t1651` | 0 |
| `python3.14 -B -s scripts/t1651_run.py control <dl> results/t1651` | 0 |
| `python3.14 -B -s scripts/t1651_run.py score <dl> results/t1651` (before the fix) | 1 |
| `python3.14 -B -s scripts/t1651_run.py score <dl> results/t1651` | 0 |
| `sh scripts/t1651_repeat.sh <dl> results/t1651 <scratch>` | 0 |
| `python3.14 -B -s scripts/t1651_sizes.py` | 0 |
| `python3.14 -B -s scripts/t1651_graph.py` | 0 |

The repeat runs every stage with `PYTHONHASHSEED=1` and compares each JSON file byte for byte.
No value depends on set order.
