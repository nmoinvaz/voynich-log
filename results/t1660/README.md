# T1660 · Latin abbreviations inside the line

**Control-failed at the forecast gate.** With the eligible words in
these manuscripts, a planted rightward shift of .03 passed the
two-sided test in only 15.29% of forecast copies. The calibration
cannot tell whether these scribes used signs farther along the line.
It provides no evidence for or against a shared scribal habit.

| Decision | Result | Required |
|---|---:|---:|
| Null draws shifted by +.03 passing p < .01 | 1529/10000 | at least 9700/10000 |
| Forecast power | .1529 | .97 |
| Positive control | withheld | at least 18/20 |

| Varying lines | Shuffle mean | Shuffle SD | Exact SD | Frozen refutation band |
|---:|---:|---:|---:|---:|
| 661 | −.000063 | .019519 | .019526 | ±.048797 |

The plant is about 1.54 shuffle SDs. The forecast shifts the pooled
null by the plant size because adding the same shift in every class
adds it to the weighted mean. This omits extra variability from
implanting an effect in actual copies. The forecast alone requires
stopping. The band is recorded for audit and was never applied.

## Eligible classes

Each row needed at least 30 occurrences of each form inside lines
of four or more words in one manuscript. Five combinations qualified
across 21 manuscripts. The signs were common in some manuscripts
where the corresponding letters were scarce.

| Manuscript | Class | Sign | Letters | Total | Observed D |
|---|---|---:|---:|---:|---|
| BIS-193 | us | 151 | 72 | 223 | withheld |
| Latin16195 | us | 128 | 33 | 161 | withheld |
| Latin6395 | us | 92 | 35 | 127 | withheld |
| LaurentianusPluteus53.08 | et | 74 | 37 | 111 | withheld |
| UBL758 | us | 64 | 115 | 179 | withheld |
| **All eligible** | | **509** | **292** | **801** | **withheld** |

No per, pro or con comparison reached the floor. See classes.csv
for all inclusions and exclusions and inventory.csv for the physical
line and inner-token counts. The rule stopped the pooled, per-class,
per-manuscript, last-word, glyph-midpoint and line-HPOS measurements.
None of these withheld values represents zero.

## Choices and limits

The coordinator resolved the conflicting position definitions before
class selection. The deciding measure would use word index over full
line length minus one, matching T1607. The glyph midpoint would be
descriptive. Every ALTO line has a single String. Line HPOS can locate
a line on its page but cannot locate a word within it. The coordinator
also specified a two-sided test and confirmed the original-only file
selection. See plan.md for times. No decision threshold changed.

The preliminary sign inventory included alternate exports, doubling
the number of files. T1637's original manifest avoids that duplication.
U+204A is punctuation in Unicode. This test explicitly preserves it
alongside T1552's letters and private-use signs. The string matches
are mechanical. They cannot establish that every matched spelling
has the proposed expansion or that a manuscript has a single hand.
The gate was applied as planned.

## Provenance and checks

The Latin transcriptions are from [CREMMA Medii Aevi](https://github.com/HTR-United/CREMMA-Medieval-LAT/tree/292525969ad98380b398e6606a9c2a36d51913ae),
Thibault Clérice, Alix Chagué and Malamatenia Vlachou Efstathiou,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See
[the T641 source notes](../t641/sources.md) for credits. The derived
tables report normalized counts and synthetic permutations only.
All 121 original file digests matched inputs.txt from T1637.

The plan at fb1f46bc preceded the class list at f8425674. The
forecast code at db7c2bcd preceded the frozen band at 0c20d96c.
The null discarded written order inside each line before shuffling.
Each slot used the coefficient of its sign or letter in the pooled
contrast. A constant line contributes zero after centering.
For an independent variance check, multiply the sum of squared
centered coefficients by the sum of squared centered slot positions,
divide by the inner slot count minus one, then sum across lines.
The resulting SD differs from the shuffled SD by less than .04%.

Use one process at niceness 10. RUN denotes the 3.14 interpreter
with flags `-I -B`. C denotes scripts/t1660_counts.py and F denotes
scripts/t1660_forecast.py. Set DATA to the local dl root and OUT to
results/t1660. For a repeat use a fresh output directory under it
containing a copy of inputs.txt.

| Command | Exit |
|---|---:|
| RUN C --verify | 0 |
| RUN C --mutate | 1 expected |
| RUN F --verify | 0 |
| RUN F --mutate | 1 expected |
| RUN C DATA OUT | 0 both runs |
| RUN F DATA OUT | 0 both runs |
| Byte comparison of each generated CSV | 0 each |

Both executions produced byte-identical classes.csv, inventory.csv,
null.csv and forecast.csv. Checks include a toy enumeration of every
inner permutation and a tie in the two-sided tail. File order,
coefficients and types are sorted or read in fixed order. No hash
iteration affects results, so the conditional seed sweep does not
apply.
