# T913: does a rare word's common look-alike sit above it more than below?

**Verdict: control-failed.** The gate lacked power. Copies with look-alikes planted above to
`A` = .09 read supported in 195 (ZL) and 206 (IT2a) of 500 trials, under the bar of 400. The
manuscript's `A` was not read, so nothing is known about the question itself.

`A` is how much more often the look-alike sits above than below, as a share of the mean rate.

## Gate

| copies, of 500        | bar                  | ZL          | IT2a        |
| --------------------- | -------------------- | ----------: | ----------: |
| unplanted, supported  | <= 10                |           7 |           2 |
| unplanted, reversed   | <= 10                |           9 |           2 |
| planted, supported    | >= 400               |     **195** |     **206** |
| planted, refuted      | <= 25                |           4 |           1 |
| unplanted, refuted    | 250 to read refuted  |         160 |         152 |
| planted mean `A` (se) | near .09             | .084 (.040) | .088 (.041) |

| control, no planting | bar         |     A |   se |    p |
| -------------------- | ----------- | ----: | ---: | ---: |
| Timm published       | must pass   |  .112 | .039 | .004 |
| Latin                | must not    |  .050 | .165 |  .38 |
| Italian              | must not    | -.388 | .125 | .995 |
| Naibbe ciphertext    | must not    |  .111 | .053 | .013 |

`p` is one-sided, for above over below.

## Why the power was wrong

The filing expected se .025 and about 90% power. The se is .041. I scaled it by the count of rare
words, as if each met as many common look-alikes as in Timm's text. It does not.

| text                        | rare words | hits, above and below |
| --------------------------- | ---------: | --------------------: |
| Timm published              |      3,162 |                 3,493 |
| ZL, mean of shuffled copies |      6,275 |                 2,546 |
| IT2a, the same              |      6,185 |                 2,400 |

At se .041 the bar of 80% needs `A` near .13, above Timm's mean.

## To note before any redesign

- **Two controls with no copying stray far.** Italian would read reversed (about .005 the other
  way) and the Naibbe ciphertext misses the supported p bar narrowly (.013), at `A` = .11. The pilot
  read Naibbe at .011, with first lines kept and letters as units.
- ZL's non-first lines hold 6,275 rare and 21,824 common words, not the filed 6,459 and 21,582. The
  pilot's parser kept `[a:b]` readings as written. IT2a matches the filing.

## Checks

- Plan and script committed before the gate, gate committed before the verdict.
- `gate` and `run` rerun without `-I`: `gate.csv` and `verdict.csv` byte-identical.
- `run` wrote the verdict from `gate.csv` alone and stopped before reading the manuscript.

## Files

`plan.md`, `gate.csv`, `verdict.csv`, `hits.csv`; `scripts/t913_above.py gate|run DATA`;
`scripts/t913_hits.py DATA` (hit counts on the shuffled copies, written after the gate).
