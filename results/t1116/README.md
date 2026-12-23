# T1116: recount of T834's failed gate (issue #719)

**Verdict: refuted.** The gate still fails and T834 stays undecided, but its detection counts do not follow from its
stated rule: three of four miss by more than 3 Monte Carlo SE, and IT2a plant-long fails (675) where T834 passed it
(815, results/t834/gates.csv:7). T834 calibrates the plant size `c` on 10 permutations, and at its own `c` values all
four counts reproduce. No manuscript rho was computed.

## Judged run (T834's reading, seed 1116)

| item | published | recount | bar or window | result |
|---|---|---|---|---|
| paragraphs, 10+ words, strata (both readings) | 280; 261 / 262; 236 in 6 | same | exact | match |
| null sd, ZL / IT | .0895 / .0890 | .0894 / .0894 | +-.0014 | match |
| swap | exact | exact | exact | match |
| scramble, ZL / IT | 92 / 94 | 91 / 80 | <= 70 | match, both fail |
| plant-short, ZL | 739 | 772 | 697-781 | match, fails |
| plant-long, ZL | 671 | 744 | 626-716 | **miss**, fails |
| plant-short, IT | 683 | 562 | 639-727 | **miss**, fails |
| plant-long, IT | 815 (pass) | 675 | 778-852 | **miss**, fails |

Failing cases are in `checks.csv`: gates.csv lines 4, 6 and 7.

## Why the detections miss

The plan says `c` is calibrated so the mean expected rho is -.20 (or +.20), but not over how many copies. T834 uses
10 permutations, whose own mean rho is off zero by about .03. The calibrated `c`, and so the detection count, moves
with whichever permutations are drawn.

| row | published | at published `c` | `c` from 400 permutations | 20 calibration seeds, range | seeds within 3 SE | seeds >= 800 |
|---|---|---|---|---|---|---|
| ZL plant-short | 739 | 767 | 701 | 479-844 | 4 | 3 |
| ZL plant-long | 671 | 673 | 709 | 545-875 | 7 | 2 |
| IT plant-short | 683 | 701 | 725 | 563-923 | 5 | 8 |
| IT plant-long | 815 | 798 | 719 | 536-880 | 1 | 2 |

No seed of the 20 matches all four rows. All 20 match both scramble rows and none passes them (73-113).
These columns count the rho bar alone, without the permutation p, which changes a count by at most 1.

T834's own `calibrate` also takes strata from `set(s)`, so its `c` changes with Python's hash seed under the fixed
label 834 (`hashseed.csv`, 12 hash seeds):

| row | published `c` | range over hash seeds |
|---|---|---|
| ZL plant-short | .310 | .231-.308 |
| ZL plant-long | .261 | .207-.371 |
| IT plant-short | .283 | .237-.388 |
| IT plant-long | .324 | .224-.340 |

What does hold: the scramble bar of 70 is nearly out of reach. The drawn null puts .093 / .092 of copies past the rho
bar in either direction, so 70 or fewer calls in 1,000 has probability .005 / .007. With `c` from 400 permutations
all four plant rows fail (701-725).

## Unstated steps (adopted from T834 after the blind pass, so fitted)

| step | T834 (judged) | blind default | effect of the blind default |
|---|---|---|---|
| pages read | `f<n>r/v` headers only | every page | ZL held 236 to 238 (`fRos`) |
| `<...>` tags | deleted, so `<->` joins two words | separate words | none alone |
| `{x}` | keeps `x` | left in place | none alone |
| words | split on `.` `,`; a chunk counts only if wholly a-z | every a-z run | ZL 10+ words 261 to 262 |
| P line with no word | opens no paragraph | opens one | none |
| the three text rules together | | | ZL held 236 to 238 (`f75v.1`, `f84v.46`) |
| all five together | | | ZL held 236 to 240, IT unchanged |
| missing `$L` | own stratum | own stratum | none (all under 8) |
| rank fraction | (rank-1)/(n-1) | (rank-.5)/n | plants 774, 745, 560, 676 |
| calibration target | rho of the expected planted y | mean realized rho | plants 781, 750, 569, 697 |
| calibration size | 10 permutations | 400 | plants 701, 709, 725, 719 |

Plant order: ZL short, ZL long, IT short, IT long; the judged counts are 772, 744, 562, 675.
`unstated.csv` and `calibration.csv` hold the full rows. T857 already recorded the `<->` join, in T843's reader.

## How independent

- The blind pass (`blind/`, commit 56768f38) was pushed before reading T834's scripts, logs or CSVs. The issue
  comments read before it already mentioned the hash-seed effect.
- Blind results: ZL 240 and IT 236 held paragraphs; scramble 83 / 84; plants 691, 762, 710, 745.
- After the blind pass, the script gained switches and a separate random stream for the permutation p, so `blind/`
  reproduces at its own commit only.
- `t1116_hashseed.py` imports T834's reader and calibration as a diagnostic. No judged number comes from it.
  Its unit check agrees on stratum, words and glyph total for all 261 / 262 paragraphs (`units.csv`).
- Not recounted (outside the gate): T834's controls, restricted set and page units.

## Run

Python 3.10.0 standard library, one process, below-normal priority. numpy is needed only by `t1116_hashseed.py`.

```sh
sh scripts/t1116_run.sh <dl/ivtff> results/t1116 <scratch dir>
```

`run/`, `checks.csv`, `calibration.csv`, `hashseed.csv`, `unstated.csv` and `units.csv` were byte-identical over two
runs. The comparison controls (a shifted published value, an 11-word floor) were both rejected.
