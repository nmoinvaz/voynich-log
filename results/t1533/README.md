# T1533: recount of the T913 power gate

**Verdict: supported.** All 40 deciding values match and no check fails. The gate fails as logged:
look-alikes planted above to `A` = .09 read supported in 199 (ZL) and 218 (IT2a) of 500 copies,
against a bar of 400. The call is control-failed. The manuscript's `A` on unshuffled lines was not
computed.

## Gate

| copies, of 500        | bar    |          ZL T913 |          ZL here |        IT2a T913 |        IT2a here |
| --------------------- | ------ | ---------------: | ---------------: | ---------------: | ---------------: |
| unplanted, supported  | <= 10  |                7 |                3 |                2 |                4 |
| unplanted, reversed   | <= 10  |                9 |                2 |                2 |                5 |
| planted, supported    | >= 400 |              195 |              199 |              206 |              218 |
| planted, refuted      | <= 25  |                4 |                0 |                1 |                0 |
| unplanted, refuted    | 250    |              160 |              155 |              152 |              139 |
| planted mean `A` (se) | .09    |      .084 (.040) |      .085 (.040) |      .088 (.041) |      .091 (.041) |
| hits on copies        |        |            2,546 |            2,544 |            2,400 |            2,396 |

| exact on fixed text  | T913   | here   |
| -------------------- | -----: | -----: |
| ZL rare tokens       |  6,275 |  6,275 |
| ZL common tokens     | 21,824 | 21,824 |
| IT2a rare tokens     |  6,185 |  6,185 |
| Timm rare tokens     |  3,162 |  3,162 |
| Timm hits            |  3,493 |  3,493 |

Timm reads `A` .112, se .039, p .0036 (logged .112, .039, .004) and passes. The Latin, Italian and
Naibbe rows are taken as printed and were not rebuilt, so this recount does not test them.

The committed loader (braces removed, letters kept) gives the logged counts. No older loader was
needed.

## What ran

Python 3.14 standard library, one process at `nice -n 10`, 500 copies, 100,000 flips, 10,000 page
resamples. No 100-copy shortcut.

```sh
python3.14 -B -s scripts/t1533_recount.py ~/Source/voynich-log/dl <scratch>/run.csv   # twice, exit 0
cmp <scratch>/run5.csv <scratch>/run6.csv                                             # exit 0
python3.14 -B -s scripts/t1533_checks.py results/t1533/counts.csv results/t1533/checks.csv  # exit 0
```

- `counts_blind.csv` and `checks_blind.csv`: the first pass, committed before any T913 script was
  opened (script at 4c5f9a37). Also 40 of 40, with 200 and 221 planted supported.
- `counts.csv` and `checks.csv`: with the reviewed code's two conventions (each planted spot
  replaced once; plant number by proportional correction).
- Each pair of runs was byte-identical under Python's default randomized hashing.

## Not matched, not deciding

Plant numbers are 115 and 111 here, against 116 and 112. They are calibrated on 100 random copies.
The plan set no tolerance for them and did not make them deciding. The blind pass, with another
search, gave 116 and 112.

## Unstated steps

`unstated.csv` lists each with its effect. None changes a row's outcome.

## Text slips

1. `results/t913/README.md:48` says "IT2a matches the filing". The filing (issue #516, T913 row)
   gives one pair, 6,459 rare and 21,582 common, for ZL only. IT2a has 6,185 and 21,258.

## Notes

- `scripts/t913_above.py:40-59` reads its texts from folders (`voynich_20261028`, `voynich_phase6`,
  `voynich_phase28`) that are not under `dl`. The ZL, IT2a and Timm inputs used here reproduce the
  counts.
- Exploratory, after the results: keeping `[a:b]` as written gives 6,457 and 21,584 on ZL, close
  to the filed 6,459 and 21,582 that `README.md:47-48` attributes to that choice. IT2a has no such
  readings.
