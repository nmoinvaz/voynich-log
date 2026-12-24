# T1790 gate

T1785's gate output, rerun, is byte-identical to `results/t1785/gate.md`.

## IT2a, recomputed against `results/t1785/score.json`

| pages as | pages | pairs | link | beyond page topic | share mean | share median | all fields equal |
|---|---:|---:|---:|---:|---:|---:|---|
| A | 114 | 9453 | 0.0787 | 0.0513 | 0.3479 | 0.3521 | yes |
| B | 52 | 9745 | 0.1597 | 0.1258 | 0.2124 | 0.2086 | yes |

## Timm counts, bar 3,000 neighbor pairs

| pages as | target words | lines | words | pages | words/page | pairs | verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| A | 96.49 | 1200 | 10832 | 113 | 95.9 | 9632 | pass |
| B | 211.54 | 1200 | 10832 | 52 | 208.3 | 9632 | pass |

## T1785's gate output as rerun

### T1785 gate

IT2a words per page (counts only): A 96.49, B 211.54.

#### Neighbor pairs, bar 3,000

| control | units | words | pairs | verdict |
|---|---:|---:|---:|---|
| Macer | 56 | 11000 | 9221 | pass |
| Dioscorides | 150 | 11000 | 9711 | pass |
| Apicius | 209 | 7381 | 6470 | pass |

#### Positive control: page-bound spelling in the Latin Bible, bar rise >= .04

| pages as | seed | raw share | planted share | rise | verdict |
|---|---:|---:|---:|---:|---|
| A | 1785 | 0.0593 | 0.1358 | +0.0765 | pass |
| A | 1786 | 0.0570 | 0.1306 | +0.0736 | pass |
| A | 1787 | 0.0398 | 0.1073 | +0.0674 | pass |
| A | 1788 | 0.0657 | 0.1166 | +0.0509 | pass |
| A | 1789 | 0.0651 | 0.1432 | +0.0781 | pass |
| B | 1785 | 0.0373 | 0.1066 | +0.0693 | pass |
| B | 1786 | 0.0412 | 0.0949 | +0.0537 | pass |
| B | 1787 | 0.0435 | 0.1230 | +0.0795 | pass |
| B | 1788 | 0.0335 | 0.0885 | +0.0550 | pass |
| B | 1789 | 0.0329 | 0.0961 | +0.0632 | pass |

#### Negative control: Latin Bible lines dealt to pages at random, bar |share| <= .05

| pages as | seed | share | verdict |
|---|---:|---:|---|
| A | 1785 | +0.0173 | pass |
| A | 1786 | +0.0077 | pass |
| A | 1787 | +0.0088 | pass |
| A | 1788 | +0.0123 | pass |
| A | 1789 | +0.0315 | pass |
| B | 1785 | +0.0048 | pass |
| B | 1786 | +0.0071 | pass |
| B | 1787 | +0.0165 | pass |
| B | 1788 | +0.0071 | pass |
| B | 1789 | +0.0059 | pass |

T1785 gate: pass

gate: pass
