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

