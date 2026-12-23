# T1146 · Do longer zodiac labels have more room?

**Supported for reproduction.** Both readings reproduce T435's primary
clock table. F491 remains exploratory. The recount uses the same 20 rings
and 258 labels per reading, with ZL clock positions in both.

Label length and available space remain positively associated in both
readings after adjusting for position in the sequence. The position effect
after adjusting for space is weaker and less consistent. The data cannot
tell us whether the writer fitted labels to figures or spaced figures to
fit labels. The correlations do not measure the proportion of the trend
explained by spacing.

| Reading | Length against | Original rho | Recount rho | Original p | Recount p |
|---|---|---:|---:|---:|---:|
| ZL3b | Room | .266 | .265568 | .0002 | .0002 |
| ZL3b | Order given room | .133 | .132875 | .0308 | .0296 |
| ZL3b | Room given order | .165 | .165357 | .0092 | .0108 |
| IT2a | Room | .280 | .280143 | .0002 | .0002 |
| IT2a | Order given room | .108 | .107567 | .0666 | .0594 |
| IT2a | Room given order | .183 | .183344 | .0044 | .0034 |

## Independent draws

Each count is the number of 5,000 shuffled statistics at least as large
as observed. The four-decimal published p uniquely identifies the original
count under the add-one rule. No exceedance in either run gives the lowest
attainable reported p. This does not imply a zero population probability.

| Reading | Length against | Original count | Recount | Accepted recount interval |
|---|---|---:|---:|---:|
| ZL3b | Room | 0 | 0 | 0–0 |
| ZL3b | Order given room | 153 | 147 | 122–178 |
| ZL3b | Room given order | 45 | 53 | 33–65 |
| IT2a | Room | 0 | 0 | 0–0 |
| IT2a | Order given room | 332 | 296 | 274–354 |
| IT2a | Room given order | 21 | 16 | 9–28 |

These are conditional 99.9% intervals for simulation agreement. For
combined count K, a recount of j has weight C(5000,j) × C(5000,K−j).
Integer cumulative counts give the .0005 and .9995 quantiles. Under a
common permutation probability with independent runs the chance that
any of the six comparisons fails from simulation noise is at most .006.
The intervals do not quantify uncertainty over manuscripts or readers.

[Ring measurements](rings.csv) · [Scores](scores.csv) · [Checks](checks.csv)

## Unstated steps

Count these omissions in the ledger rule as plan defects. I inspected the
T435 and T432 implementation conventions before the toys. The reader,
regression, rank calculations and random draws here use only the standard
library. No reviewed code was run or imported. The [plan](plan.md) records
prior exposure. The two readings share the underlying pages and clocks.

| Detail | Convention used |
|---|---|
| Loci | Numeric folio and locus IDs with optional panel digit, Lz only. A page change or @ starts a group in ZL file order. Ignore intervening other loci. |
| Alignment | Use ZL page, integer locus, starts and clock in both readings. Remove rows lacking a clock or the chosen reading's glyphs before the eight-label cutoff. |
| Glyphs | Remove tags, select first alternatives and concatenate lowercase letters before merging ch, sh, cth, ckh, cph and cfh. |
| Space | Forward minute gaps wrap at 720. Average both adjacent gaps inside a ring. Each endpoint uses one gap only. No edge joins the last label to the first. |
| Adjustment | Fit each raw variable on the control with an intercept within its ring. Rank the two sets of residuals afterward. Midranks for ties, zero correlation for a constant. |
| Pooling | Give each ring equal weight. Use a common shuffled vector for all three measures in a draw. Count ties in the upper tail and add one to numerator and denominator. |

No S71, hour profile or word analysis was run. F1208's unscripted ar count
remains unresolved. It enters none of these measurements.

## Gate and replay

Commit cd21cead froze the plan and [passing toy checks](toy.csv) before
scoring. Suppressing clock wrap makes the toy's first gap negative and
must exit 1. From the worktree root on this host run

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1146_recount.py --toy --verify
nice -n 10 python3 -I -B scripts/t1146_recount.py --verify
nice -n 10 python3 -I -B scripts/t1146_recount.py --mutate
```

Omit both verification flags to regenerate the tables. The recount uses
independent streams seeded with the strings `1146 ZL3b` and `1146 IT2a`.

| Input | SHA-256 |
|---|---|
| `$DATA/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `$DATA/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

The verification run matched all four CSV files byte for byte. The deliberate mutation failed as required.
