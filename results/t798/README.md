# T798 · Words beside a shared drawing gap

[Plan](plan.md) · [Controls committed before scoring](controls.md) · [Agreement](agreement.csv)

**The pooled comparison gives no clear evidence that a restart word is less secure.**
Agreement on the right word was 0.59 percentage points lower than at matched ordinary cuts.
The paired page interval runs from 3.62 points lower to 2.16 higher. This exploratory result
applies only where both readings give the same complete glyph stream and mark the same cut.

Across all shared cuts with a shifted word index, the word on the right still has the
same span in 55 of 56 cases. The left word agrees in 43. Counting words from the start
of the line can therefore make a restart look less consistent than its local reading.

## Coverage

The [source manifest](../t793/sources.csv) records both cached readings. The numeric
T442 locator omits eleven ZL foldout P loci on fRos. The [inventory](../t793/lines.csv)
confirms all eleven lack drawing marks and have no IT2a counterpart.
[Coverage](coverage.csv) includes them in the full P count.

| Scope | ZL3b | IT2a |
|---|---:|---:|
| P loci | 4,130 | 4,118 |
| Matched loci | 4,118 | 4,118 |
| Identical glyph streams | 2,457 | 2,457 |
| Internal literal marks in all lines | 746 | 779 |
| Internal literal marks in identical lines | 422 | 422 |
| Shared glyph cuts | 405 | 405 |

| Word index | Cuts | Pages | Matched | Matched pages | Unmatched | Control uses |
|---|---:|---:|---:|---:|---:|---:|
| All | 405 | 85 | 164 | 63 | 241 | 337 |
| Stable | 349 | 83 | 148 | 62 | 201 | 303 |
| Shifted | 56 | 37 | 16 | 14 | 40 | 34 |

[Every target](cuts.csv) records adjacent spans, control offsets and indicators.
[Unmatched cuts](unmatched.csv) have no ordinary shared boundary on that line in the
same two ZL length bins. Each matched target has equal weight regardless of the number
of available controls. A control may serve several targets.

## Exact span agreement

Raw counts include unmatched cuts. Rates and differences are for matched cuts only.
The difference is drawing minus ordinary in percentage points. Intervals are the
2.5th and 97.5th percentiles of 2,000 paired whole-page bootstrap draws per group
using Random(798). Both sides of each comparison travel together.

| Index | Measure | Raw count | Drawing % | Ordinary % | Difference | 95% interval |
|---|---|---:|---:|---:|---:|---:|
| All | Left | 390/405 | 96.34 | 98.02 | −1.68 | −5.37 to +1.62 |
| All | Right | 392/405 | 97.56 | 98.15 | −0.59 | −3.62 to +2.16 |
| All | Both | 377/405 | 93.90 | 96.17 | −2.27 | −7.11 to +2.48 |
| All | Neither | 0/405 | 0 | 0 | 0 | 0 to 0 |
| Stable | Left | 347/349 | 100 | 99.49 | +0.51 | 0 to +1.41 |
| Stable | Right | 337/349 | 97.30 | 99.30 | −2.00 | −4.83 to +0.42 |
| Stable | Both | 335/349 | 97.30 | 98.80 | −1.50 | −4.49 to +1.16 |
| Stable | Neither | 0/349 | 0 | 0 | 0 | 0 to 0 |
| Shifted | Left | 43/56 | 62.50 | 84.38 | −21.88 | −52.23 to +14.29 |
| Shifted | Right | 55/56 | 100 | 87.50 | +12.50 | +2.08 to +27.45 |
| Shifted | Both | 42/56 | 62.50 | 71.88 | −9.38 | −40.20 to +26.19 |
| Shifted | Neither | 0/56 | 0 | 0 | 0 | 0 to 0 |

The shifted subgroup has few matches and a perfect matched right-word rate. Its
interval is descriptive. Zero-width intervals reflect no variation in the observed
sample. They do not imply certainty about other lines.

## Why T793 found fewer moves

All 51 T793 spacing-only moves are among the [56 shared cuts with shifted indices](shifted.csv).
T793 matched equal word indices first, then paired residuals in order. T798 matches
glyph offsets first. On the following lines several marks occur in succession.
Each entry gives the glyph cut and the number of words to its left, on the same data.

| Locus | ZL cut / index | T793 assigned IT cut / index | T798 assigned IT cut / index |
|---|---:|---:|---:|
| f2r.6 | 17 / 5 | 23 / 5 | 17 / 4 |
| f2r.6 | 23 / 6 | 17 / 4 | 23 / 5 |
| f9v.7 | 20 / 5 | 24 / 5 | 20 / 4 |
| f9v.7 | 24 / 6 | 27 / 6 | 24 / 5 |
| f9v.7 | 27 / 7 | 20 / 4 | 27 / 6 |

## Reproduce

From the result commit with the project Python environment and T793's cached files run

```sh
export DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t798_controls.py "$DATA"
nice -n 10 python3 -I -B scripts/t798_spans.py "$DATA"
```

The optional final argument `pair` on the second command collapses the fixture pages
and triggered the paired-page check. All CSVs reran identically. Adding the foldout
inventory and direct T793 crosswalk left the cuts, unmatched list and agreement
table byte-identical. No opener statistic was run.
