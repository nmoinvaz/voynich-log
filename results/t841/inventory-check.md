# Inventory check before any ordered measurements

The first gate stopped at `ValueError: P inventory mismatch` while checking
all P identifiers for equality. The comparison included panels outside the
registered A/B scope.

| File | T794 P loci | T832 P loci | Only in T794 | Only in T832 |
|---|---:|---:|---:|---:|
| ZL3b | 4,130 | 4,119 | 11 | 0 |
| IT2a | 4,118 | 4,118 | 0 | 0 |

Every extra key was on fRos, outside T832's A/B page map. T794 accepts
panel names containing letters alone after f. T442, which supplies T832,
expects numbered recto or verso panels. The revised check requires exactly
these out-of-scope differences and identical ordered lists of P keys on
every A/B page. It passed before running the plants. No sample rule changed.
