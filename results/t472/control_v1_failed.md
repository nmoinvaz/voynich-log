# Control design v1 (kept, failed)

Strip = the Naibbe alpha table only (23 spellings per role), table k = strip rotated by floor(k*23/n).
Smoke run on layout A, line restart, before any Voynich scoring (diag, 1 replicate each):

| Layout | Text | Words split as the cipher did | Blind units per word (1 / 2) | True unit types |
|---|---|---:|---|---:|
| A | original Naibbe | 0.926 | 5470 / 5724 | 390 |
| A | one table (n=1) | 0.500 | 11050 / 144 | 67 |
| A | n=2 | 0.528 | 10735 / 459 | 69 |
| A | n=3 | 0.508 | 10962 / 232 | 69 |
| A | n=13 | 0.516 | 10870 / 324 | 69 |
| B | original Naibbe | 0.945 | 12059 / 10937 | 396 |
| B | one table (n=1) | 0.488 | 22924 / 72 | 68 |
| B | n=2 | 0.494 | 22807 / 189 | 69 |
| B | n=3 | 0.490 | 22893 / 103 | 69 |
| B | n=13 | 0.486 | 22996 / 0 | 69 |

With 23 spellings per role the T423 mdl segmenter keeps nearly every word whole, so blind units are not the planted units
and z at the planted n is ~0 (blind z_G at n=3: 0.3; oracle units: 195). The design cannot test the blind pipeline.
Cause: too few unit types (69 against Naibbe's ~400), not the cycling. Replaced by v2 (strip = all six Naibbe tables,
see plan.md, Amendment 1).
