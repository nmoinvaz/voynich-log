## T434i: does a page's text stop where its last paragraph ends, or where the page runs out?

fill = last line's width / mean width of the paragraph's other lines. D = fill of the page's last paragraph minus the mean fill of the page's other paragraphs, averaged over pages. 95% CIs from 1,000 page bootstraps.

### ZL

| Text | Pages | Fill, page's last paragraph | Fill, other paragraphs | Share >= .9, last | Share >= .9, other | D (95% CI) |
|---|---:|---:|---:|---:|---:|---|
| Negative: last fill swapped with another paragraph's | 79 | 0.614 | 0.623 | 0.05 | 0.05 | -0.010 (-0.033 to +0.015) |
| Positive: half the pages cut mid-paragraph | 79 | 0.796 | 0.623 | 0.43 | 0.05 | +0.172 (+0.118 to +0.232) |
| Calibration: every page cut mid-paragraph | 79 | 0.987 | 0.623 | 0.94 | 0.05 | +0.364 (+0.312 to +0.413) |

Controls (ZL): pass. E1 = +0.364; refute bar E1/4 = +0.091.

### IT2a

| Text | Pages | Fill, page's last paragraph | Fill, other paragraphs | Share >= .9, last | Share >= .9, other | D (95% CI) |
|---|---:|---:|---:|---:|---:|---|
| Negative: last fill swapped with another paragraph's | 92 | 0.621 | 0.630 | 0.09 | 0.08 | -0.009 (-0.035 to +0.017) |
| Positive: half the pages cut mid-paragraph | 92 | 0.784 | 0.630 | 0.48 | 0.08 | +0.155 (+0.095 to +0.210) |
| Calibration: every page cut mid-paragraph | 92 | 0.997 | 0.630 | 0.93 | 0.08 | +0.367 (+0.328 to +0.403) |

Controls (IT2a): pass. E1 = +0.367; refute bar E1/4 = +0.092.
