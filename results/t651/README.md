# T651 · The excess of q above ch replicates in GC2a

A line opening with q has a line opening with ch immediately below it
more often than a shuffle of middle lines within each paragraph predicts.
The direction remains clear even after fixing how many times those two
openings are neighbors in either order in each paragraph.

| Reading | Paragraphs | q above ch | ch above q | Forward p | Orientation p |
|---|---:|---:|---:|---:|---:|
| ZL3b | 712 | 63 | 23 | 6.83e-12 | 2.00e-6 |
| GC2a | 750 | 62 | 25 | 6.74e-10 | 2.02e-5 |
| ZL with unanimous classes | 652 | 52 | 17 | 5.26e-10 | 2.54e-5 |

The distance statistic subtracts reverse from forward counts. Dividing by
the number of eligible pairs at each distance gives the deciding rates.
Only the GC2a q above ch row decides replication.

| Reading | Adjacent | Two lines apart | Three lines apart | Adjacent rate | Rate at two | Rate at three |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b | 40 | −1 | 3 | 0.012081 | −0.000385 | 0.001538 |
| GC2a | 37 | 0 | 6 | 0.011312 | 0 | 0.003229 |
| ZL with unanimous classes | 35 | 0 | 2 | 0.012090 | 0 | 0.001210 |

[Plan](plan.md) · [Full tables and controls](tables.md) · [GC sources and conversion](../t442/sources.md)

## What the readings share

T586 selected this pair on ZL. GC uses a different alphabet but reads
the same pages. T442 learned its conversion from ZL and IT2a. T637 uses
the first readable word and the paragraph marks supplied by the editor.
In four GC forward pairs an unreadable first word promoted a later word
on the lower line. Neither opener was promoted in the other 58 pairs.

The agreement check keeps whole ZL paragraphs. Matching page and line
identifiers dropped three paragraphs with a missing readable line and
57 with a disagreement on q, ch or other. Other includes every remaining
glyph. Agreement on the full opening word or paragraph boundary is not
required. This subset is selected for agreement and serves as a sensitivity
check. It is not a new sample.

In the descriptive GC comparisons, o above q and d above q both have their
largest signed rate on adjacent lines. The orientation p for d above q is
0.0113, above the cutoff used for the primary pair. These patterns do not
establish the writer's method or the meaning of the text.

## Checks and reproduction

ZL returned the T643 counts and T644 differences. Native and converted
GC tokens agreed through T637. The exact tests keep each paragraph's
first, second and last lines fixed. All 20 GC plants at 63 forward pairs
passed the combined rule. None of the 20 plain shuffles passed.
Deliberate locus, reference-direction and plant errors stopped their
respective checks. A fresh run reproduced the tables byte for byte.

From this worktree with NumPy, the T442 IVTFF cache and standard sibling checkouts, run

```sh
nice -n 10 python3 -I -B scripts/t651_openings.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t651/tables.md -
```

For deliberate failures append `--mutate=locus`, `--mutate=reverse` or
`--mutate=plant` to the Python arguments before the pipe.
