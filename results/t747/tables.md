# T747: do full paragraph-final lines end like crowded lines?

## Gate (planted odds 1.5, 20 exchanged copies; detected = interval lower end above 1)

| Reading | Sample | Detected of 20 | Unplanted: lower end above 1 | Unplanted: upper end under 1.5 | Pages | Informative strata | Testable |
|---|---|---:|---:|---:|---:|---:|---|
| IT2a | A | 2 | 0 | 3 | 114 | 34 | no |
| IT2a | B | 5 | 0 | 7 | 82 | 48 | no |
| ZL3b | A | 2 | 0 | 2 | 114 | 27 | no |
| ZL3b | B | 4 | 0 | 7 | 82 | 39 | no |

**Verdict: untestable. The gate for ZL B detected fewer than 16 of 20 planted copies, so no observed odds were computed.**

## Lines available (counts, not odds; ZL and IT2a, lines with a readable last word)

| Reading | Sample | Pages | Full final | Short final | Middle | First | Full final in a stratum with middle lines |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL | B | 82 | 51 | 421 | 1491 | 471 | 49 |
| ZL | A | 114 | 37 | 195 | 1077 | 230 | 30 |
| ZL | All | 206 | 103 | 629 | 2606 | 729 | 86 |
| IT | B | 82 | 64 | 414 | 1495 | 477 | 58 |
| IT | A | 114 | 47 | 192 | 1064 | 238 | 38 |
| IT | All | 206 | 125 | 619 | 2598 | 743 | 103 |


## Exploratory gate, strata by page only (added after the fixed gate failed; same plant, 20 copies)

| Reading | Sample | Full final lines | Detected of 20 | Unplanted: lower end above 1 | Unplanted: upper end under 1.5 | Testable |
|---|---|---:|---:|---:|---:|---|
| IT2a | All | 121 | 7 | 0 | 8 | no |
| IT2a | B | 64 | 3 | 0 | 0 | no |
| ZL3b | All | 100 | 9 | 2 | 8 | no |
| ZL3b | B | 51 | 6 | 1 | 3 | no |

![Gate detection](t747.svg)
