# T559 results

## Structure (counted before scoring)

Rings: 32; labels 363; unreadable 8. Rings with a tied largest gap (within 1 degree): 18.
Rings whose angle order from the gap equals locus order, by tie rule: pos 10 of 32; pos_first 4 of 32; pos_last 8 of 32.
Weighted mean Spearman of angle position (first-tie rule) with locus position: -0.108.

C0 code check: locus-order statistic on the real rings +0.1649; T527 reported +0.1649: pass.

## Controls (synthetic ZL-format files, real layout and clocks, real labels permuted within each ring, read back through the same parser)

Tie rule: first tied gap clockwise from the top. 400 files per row; 2000 permutation draws per file; p two-sided.

| Row | Test scored | Share with p < .01 | Required |
|---|---|---:|---|
| R1 planted lengthening by angle (+1 glyph over the ring) | angle | 0.945 | >= .90 |
| R2 unplanted rings | angle | 0.010 | <= .02 |
| R3 planted by locus order | angle | 0.005 | descriptive |
| R3 planted by angle | locus order | 0.013 | descriptive |
| R3 planted by locus order | locus order | 0.968 | descriptive |
| R3 unplanted | locus order | 0.020 | descriptive |

Pass (R1, R2): yes.

## Manuscript score (registered)

| Test | Statistic | Null sd | p (two-sided) | Bar |
|---|---:|---:|---:|---|
| Ring: length vs angle from the gap, tie to first | -0.0020 | 0.0557 | 0.97094 | favored rho > 0 and p < .01; refuted p > .2 |

Verdict: refuted.

### Per ring (angle, tie to first)

| Page | Type | n | rho |
|---|---|---:|---:|
| f69r | Ro | 22 | -0.14 |
| f69v | Ri | 28 | +0.27 |
| f70r1 | Ri | 9 | +0.06 |
| f70r1 | Ri | 6 | +0.21 |
| f70v1 | Lz | 10 | +0.75 |
| f70v1 | Lz | 5 | -0.30 |
| f70v2 | Lz | 19 | -0.37 |
| f70v2 | Lz | 10 | -0.15 |
| f71r | Lz | 10 | +0.03 |
| f71r | Lz | 5 | +0.95 |
| f71v | Lz | 10 | +0.42 |
| f71v | Lz | 5 | -0.45 |
| f72r1 | Lz | 10 | -0.26 |
| f72r1 | Lz | 5 | +0.29 |
| f72r2 | Lz | 5 | -0.37 |
| f72r2 | Lz | 15 | -0.60 |
| f72r2 | Lz | 9 | -0.44 |
| f72r3 | Lz | 12 | +0.29 |
| f72r3 | Lz | 11 | -0.22 |
| f72r3 | Lz | 7 | +0.87 |
| f72v1 | Lz | 20 | +0.13 |
| f72v1 | Lz | 10 | -0.46 |
| f72v2 | Lz | 18 | -0.05 |
| f72v2 | Lz | 12 | -0.29 |
| f72v3 | Lz | 18 | -0.13 |
| f72v3 | Lz | 12 | +0.12 |
| f73r | Lz | 4 | +0.63 |
| f73r | Lz | 16 | -0.29 |
| f73r | Lz | 10 | +0.38 |
| f73v | Lz | 4 | +0.77 |
| f73v | Lz | 16 | -0.22 |
| f73v | Lz | 10 | +0.37 |

## Descriptive and sensitivity (not used for the verdict)

| Test | Rings | Labels | rho | p |
|---|---:|---:|---:|---:|
| Angle, tie to last tied gap | 32 | 363 | +0.1152 | 0.0392 |
| Angle, T542 default tie (nearest 10:03) | 32 | 363 | +0.1026 | 0.0650 |
| Locus order, all rings (T527) | 32 | 363 | +0.1649 | 0.0030 |
| Locus order, rings where angle differs from locus order (T542 default rule) | 22 | 256 | +0.1692 | 0.0111 |
| Angle (first), same rings (T542 default rule) | 22 | 256 | -0.0500 | 0.4539 |
| Angle (first), rings where angle equals locus order (T542 default rule) | 10 | 107 | +0.1092 | 0.2838 |
| Locus order, rings where angle differs from locus order (fixed rule) | 28 | 322 | +0.1501 | 0.0109 |
| Angle (first), same rings (fixed rule) | 28 | 322 | -0.0386 | 0.5143 |
| Angle (first), rings where angle equals locus order (fixed rule) | 4 | 41 | +0.2783 | 0.0919 |
