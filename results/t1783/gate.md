# T1783 gate

IT2a words per page (counts only): A 96.49, B 211.54.

## Neighbor pairs, bar 3,000

| control | units | words | pairs | verdict |
|---|---:|---:|---:|---|
| Macer | 56 | 11000 | 9221 | pass |
| Dioscorides | 150 | 11000 | 9711 | pass |
| Apicius | 209 | 7381 | 6470 | pass |

## Positive control: page-bound spelling in the Latin Bible, bar rise >= .10

| pages as | seed | raw share | planted share | rise | verdict |
|---|---:|---:|---:|---:|---|
| A | 1783 | 0.0535 | 0.1349 | +0.0814 | FAIL |
| A | 1784 | 0.0664 | 0.1646 | +0.0982 | FAIL |
| A | 1785 | 0.0552 | 0.1310 | +0.0758 | FAIL |
| A | 1786 | 0.0562 | 0.1159 | +0.0597 | FAIL |
| A | 1787 | 0.0405 | 0.1220 | +0.0815 | FAIL |
| B | 1783 | 0.0265 | 0.1131 | +0.0866 | FAIL |
| B | 1784 | 0.0470 | 0.1286 | +0.0816 | FAIL |
| B | 1785 | 0.0569 | 0.1300 | +0.0730 | FAIL |
| B | 1786 | 0.0442 | 0.0979 | +0.0537 | FAIL |
| B | 1787 | 0.0416 | 0.1164 | +0.0748 | FAIL |

## Negative control: Latin Bible lines dealt to pages at random, bar |share| <= .05

| pages as | seed | share | verdict |
|---|---:|---:|---|
| A | 1783 | -0.0015 | pass |
| A | 1784 | +0.0069 | pass |
| A | 1785 | +0.0326 | pass |
| A | 1786 | -0.0058 | pass |
| A | 1787 | +0.0348 | pass |
| B | 1783 | +0.0053 | pass |
| B | 1784 | +0.0056 | pass |
| B | 1785 | +0.0263 | pass |
| B | 1786 | -0.0006 | pass |
| B | 1787 | +0.0214 | pass |

gate: fail
