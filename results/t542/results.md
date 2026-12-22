# T542 results

## Structure (counted before scoring)

Rings: 32; labels 363; unreadable 8. Rings whose angle order from the gap equals locus order: 10 of 32. Rings with a tied largest gap (within 1 degree): 18.
Label runs (consecutive loci of one L type, one page): herbal 32 runs, longest 1, of 4+: 0; pharmaceutical 72 runs, of 4+: 22.
Non-ring runs of 4+: 22 (types ['Lf']); labels 161; unreadable 4; pages 12.

Weighted mean Spearman of angle position with locus position over rings: 0.368 (min -0.515).

C0 code check: locus-order statistic on the real rings +0.1649; T527 reported +0.1649: pass.

## Controls (synthetic ZL-format files, real layout and clocks, real labels permuted within each run, read back through the same parser)

400 files per row; 2000 permutation draws per file; p two-sided.

| Row | Test scored | Share with p < .01 | Required |
|---|---|---:|---|
| R1 planted lengthening by angle (+1 glyph over the ring) | angle | 0.968 | >= .90 |
| R2 unplanted rings | angle | 0.005 | <= .02 |
| R3 planted by locus order | angle | 0.193 | descriptive |
| R3 planted by angle | locus order | 0.165 | descriptive |
| R3 planted by locus order | locus order | 0.975 | descriptive |
| N1 planted lengthening (+1 glyph over the run) | locus order | 0.590 | >= .90 |
| N1 planted (+0.5 glyph) | locus order | 0.083 | descriptive |
| N2 unplanted non-ring runs | locus order | 0.007 | <= .02 |
| N2 unplanted non-ring runs, share with p > .2 | locus order | 0.772 | descriptive |

Pass ring arm (R1, R2): yes. Pass non-ring arm (N1, N2): NO.

Verdict: untestable. Manuscript not scored.
