# T741 · No outer-edge lean, and the readings disagree on a line-end lean

**Mixed by the fixed rule.** Doubtful spaces do not lean toward the leaf's outer edge: recto minus verso is -.017
(95% page interval -.047 to .014) in ZL and -.006 (-.043 to .029) in GC2a, and both lie within -.05 to .05. "Writing"
also needed both readings to lean toward the line's end. ZL does (+.043, .028 to .059); GC2a does not (-.001, -.018 to
.018).

[Plan](plan.md) · [Gate](gate.md) · [Tables](tables.md) · [Added after the result](after.md)

![Lean of doubtful spaces along the line](t741.svg)

## Question and rule

If doubtful spaces come from wear at the leaf's edge, marks should lean to the right end of a line on a recto and to
the left end on a verso. A mark's position is its gap's place among the line's usable gaps (0 first, 1 last), minus the
line's average of .5. D is the recto mean minus the verso mean. The pooled excess is the mean over both sides. Both are
set against marks exchanged among each page's usable gaps. The frame is 174 single-leaf pages and 3,643 paragraph
lines; foldout panels and multi-panel pages are excluded ([list](plan.md)).

## Result

| Reading | D (95% page interval) | Recto excess | Verso excess | Pooled excess (95% page interval) |
|---|---|---:|---:|---|
| ZL | -.017 [-.047, .014] | +.035 | +.052 | +.043 [.028, .059] |
| GC2a | -.006 [-.043, .029] | -.004 | +.002 | -.001 [-.018, .018] |

- The gate passed for all pages (20 of 20 in ZL, 19 of 20 in GC2a) and for B (17, 18). It failed for A (11, 9), so A's
  D intervals do not rule out a .05 lean.
- ZL's lean toward the line's end is all in the last gap. The last gap alone is over by .071 (.054 to .088) in ZL and
  .019 (.005 to .034) in GC2a. With the last gap removed from every line, ZL's pooled excess is -.003 (-.022 to .016)
  and GC2a's -.020 (-.038 to -.000). The removal was added after the result.
- On the last gap alone, D spans 0 in both readings.
- Top lines of a page hold the expected number of marks (ratio .95 ZL, .99 GC2a). Bottom lines hold more: 1.25 in ZL
  (.97 to 1.54, exchange p .044) and 1.33 in GC2a (1.04 to 1.66, p .022). Wear predicted both ends of the page.
- The bottom lines are all paragraph-final, and final lines carry more marks per gap anywhere on the page
  ([T740](https://github.com/nmoinvaz/voynich-log/blob/main/results/t740/README.md), F832). Page-bottom lines are at
  1.25 and 1.33, other final lines at 1.05 and 1.10, on overlapping intervals. This run does not separate the two.

## Limits

- Position counts gaps, not distance on the page. A line that stops short of the margin has its end away from the
  leaf's edge, so wear there is diluted on rectos.
- The marks are two transcribers' readings. No image was measured.
- Exploratory. A and B, the last gap, and the top and bottom lines carry no verdict.

## Checks

- The gate was committed before any observed value.
- Fixtures pass. Each of the eight planted faults (`--mutate=exclude`, `drop`, `position`, `sign`, `exchange`, `page`,
  `move`, `verdict`) stops with exit 1.
- Usable gaps and marks per line equal T735's. A second ZL reader, sharing no code with T727 or T735, gives the same D
  and pooled excess.
- Two score runs gave byte-identical tables and `observed.json`.

```
t741_edges.py REPO BIBLES SCRIPTS DL fixture|gate|score
t741_after.py REPO BIBLES SCRIPTS DL
t741_graph.py
```

## Every table

### Gate

| Reading | Sample | Pages | Marks | Mean-planted-D | Found | Noisy | Within | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL | All | 174 | 2118 | +0.05030 | 20 | 0 | 19 | testable |
| ZL | A | 100 | 643 | +0.05090 | 11 | 1 | 1 | untestable |
| ZL | B | 72 | 1471 | +0.05025 | 17 | 0 | 16 | testable |
| GC | All | 174 | 1973 | +0.05021 | 19 | 0 | 19 | testable |
| GC | A | 100 | 476 | +0.05140 | 9 | 0 | 0 | untestable |
| GC | B | 72 | 1493 | +0.05020 | 18 | 1 | 15 | testable |

### Position

| Reading | Sample | Statistic | Value | Low | High | Null-mean | Null-SD | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL | All | D | -0.0172 | -0.0474 | +0.0136 | -0.00001 | 0.01370 | 0.2106 |
| ZL | All | Pooled | +0.0431 | +0.0280 | +0.0591 | -0.00002 | 0.00690 | 0.0001 |
| ZL | A | D | -0.0232 | -0.0770 | +0.0264 | -0.00017 | 0.02645 | 0.3811 |
| ZL | A | Pooled | +0.0555 | +0.0294 | +0.0814 | -0.00016 | 0.01314 | 0.0001 |
| ZL | B | D | -0.0127 | -0.0505 | +0.0240 | +0.00004 | 0.01615 | 0.4322 |
| ZL | B | Pooled | +0.0380 | +0.0197 | +0.0560 | +0.00004 | 0.00814 | 0.0001 |
| GC | All | D | -0.0061 | -0.0430 | +0.0294 | -0.00007 | 0.01430 | 0.6679 |
| GC | All | Pooled | -0.0011 | -0.0177 | +0.0176 | -0.00002 | 0.00711 | 0.8851 |
| GC | A | D | -0.0430 | -0.1015 | +0.0136 | +0.00053 | 0.03103 | 0.1594 |
| GC | A | Pooled | +0.0259 | -0.0031 | +0.0543 | +0.00009 | 0.01541 | 0.0953 |
| GC | B | D | +0.0071 | -0.0353 | +0.0471 | -0.00025 | 0.01608 | 0.6483 |
| GC | B | Pooled | -0.0088 | -0.0289 | +0.0135 | -0.00004 | 0.00801 | 0.2738 |

### Position: sides and leaves

| Reading | Sample | Recto-excess | Verso-excess | Leaves | Leaf-low | Leaf-high |
| --- | --- | --- | --- | --- | --- | --- |
| ZL | All | +0.0349 | +0.0521 | 89 | -0.0406 | +0.0055 |
| ZL | A | +0.0437 | +0.0669 | 50 | -0.0821 | +0.0253 |
| ZL | B | +0.0321 | +0.0447 | 37 | -0.0370 | +0.0124 |
| GC | All | -0.0038 | +0.0024 | 89 | -0.0369 | +0.0219 |
| GC | A | +0.0067 | +0.0497 | 50 | -0.1061 | +0.0152 |
| GC | B | -0.0056 | -0.0127 | 37 | -0.0267 | +0.0410 |

### Last gap alone

| Reading | Sample | Statistic | Value | Low | High | Null-mean | Null-SD | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL | All | D | -0.0153 | -0.0494 | +0.0175 | +0.00006 | 0.01415 | 0.2771 |
| ZL | All | Pooled | +0.0709 | +0.0538 | +0.0879 | -0.00006 | 0.00705 | 0.0001 |
| ZL | A | D | -0.0291 | -0.0955 | +0.0341 | -0.00002 | 0.02884 | 0.3148 |
| ZL | A | Pooled | +0.0890 | +0.0594 | +0.1208 | -0.00029 | 0.01433 | 0.0001 |
| ZL | B | D | -0.0073 | -0.0469 | +0.0364 | +0.00007 | 0.01611 | 0.6533 |
| ZL | B | Pooled | +0.0629 | +0.0424 | +0.0824 | +0.00004 | 0.00806 | 0.0001 |
| GC | All | D | +0.0083 | -0.0224 | +0.0366 | -0.00007 | 0.01429 | 0.5542 |
| GC | All | Pooled | +0.0190 | +0.0048 | +0.0341 | -0.00001 | 0.00712 | 0.0077 |
| GC | A | D | -0.0567 | -0.1230 | +0.0072 | +0.00026 | 0.03363 | 0.0909 |
| GC | A | Pooled | +0.0132 | -0.0179 | +0.0462 | +0.00005 | 0.01663 | 0.4527 |
| GC | B | D | +0.0297 | -0.0020 | +0.0611 | -0.00017 | 0.01567 | 0.0509 |
| GC | B | Pooled | +0.0213 | +0.0045 | +0.0389 | -0.00003 | 0.00770 | 0.0070 |

### Last gap alone: sides and leaves

| Reading | Sample | Recto-excess | Verso-excess | Leaves | Leaf-low | Leaf-high |
| --- | --- | --- | --- | --- | --- | --- |
| ZL | All | +0.0635 | +0.0788 | 89 | -0.0451 | +0.0169 |
| ZL | A | +0.0743 | +0.1033 | 50 | -0.0922 | +0.0243 |
| ZL | B | +0.0595 | +0.0668 | 37 | -0.0432 | +0.0314 |
| GC | All | +0.0227 | +0.0144 | 89 | -0.0236 | +0.0361 |
| GC | A | -0.0121 | +0.0446 | 50 | -0.1253 | +0.0064 |
| GC | B | +0.0346 | +0.0048 | 37 | -0.0027 | +0.0578 |

### Top and bottom lines

| Reading | Sample | Lines | Pages | Marks | Expected | Ratio | Low | High | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL | All | Top | 174 | 98 | 103.6 | 0.946 | 0.785 | 1.120 | 0.5637 |
| ZL | All | Bottom | 174 | 67 | 53.4 | 1.255 | 0.973 | 1.539 | 0.0441 |
| ZL | All | Both | 174 | 165 | 157.0 | 1.051 | 0.905 | 1.214 | 0.5108 |
| ZL | A | Top | 100 | 54 | 57.5 | 0.939 | 0.722 | 1.166 | 0.6135 |
| ZL | A | Bottom | 100 | 35 | 26.1 | 1.341 | 0.950 | 1.756 | 0.0662 |
| ZL | A | Both | 100 | 89 | 83.6 | 1.065 | 0.869 | 1.257 | 0.5352 |
| ZL | B | Top | 72 | 44 | 45.3 | 0.972 | 0.720 | 1.241 | 0.8783 |
| ZL | B | Bottom | 72 | 31 | 26.6 | 1.163 | 0.762 | 1.605 | 0.4194 |
| ZL | B | Both | 72 | 75 | 71.9 | 1.043 | 0.807 | 1.278 | 0.7005 |
| GC | All | Top | 174 | 81 | 82.0 | 0.988 | 0.761 | 1.214 | 0.9051 |
| GC | All | Bottom | 174 | 58 | 43.7 | 1.329 | 1.035 | 1.655 | 0.0220 |
| GC | All | Both | 174 | 139 | 125.6 | 1.107 | 0.919 | 1.296 | 0.2074 |
| GC | A | Top | 100 | 35 | 39.6 | 0.883 | 0.622 | 1.171 | 0.4335 |
| GC | A | Bottom | 100 | 27 | 17.5 | 1.541 | 1.002 | 2.075 | 0.0145 |
| GC | A | Both | 100 | 62 | 57.2 | 1.084 | 0.828 | 1.346 | 0.4993 |
| GC | B | Top | 72 | 45 | 41.1 | 1.095 | 0.749 | 1.422 | 0.5610 |
| GC | B | Bottom | 72 | 29 | 25.2 | 1.152 | 0.787 | 1.563 | 0.4573 |
| GC | B | Both | 72 | 74 | 66.3 | 1.117 | 0.841 | 1.364 | 0.3311 |

### Counts

| Reading | Sample | Side | Pages | Lines | Gaps | Marks |
| --- | --- | --- | --- | --- | --- | --- |
| ZL | All | r | 88 | 1865 | 13708 | 1104 |
| ZL | All | v | 86 | 1703 | 12175 | 1014 |
| ZL | A | r | 50 | 686 | 3875 | 316 |
| ZL | A | v | 50 | 655 | 3511 | 327 |
| ZL | B | r | 37 | 1175 | 9803 | 787 |
| ZL | B | v | 35 | 1042 | 8631 | 684 |
| GC | All | r | 88 | 1860 | 14573 | 1093 |
| GC | All | v | 86 | 1698 | 12880 | 880 |
| GC | A | r | 50 | 681 | 4045 | 264 |
| GC | A | v | 50 | 650 | 3634 | 212 |
| GC | B | r | 37 | 1175 | 10495 | 825 |
| GC | B | v | 35 | 1042 | 9209 | 668 |

### Second ZL reader, without T727 or T735 code

| Reader | Recto-marks | Verso-marks | D | Pooled |
| --- | --- | --- | --- | --- |
| second | 1104 | 1014 | -0.0172 | +0.0431 |
| registered | 1104 | 1014 | -0.0172 | +0.0431 |

### Last gap removed from every line

| Reading | Sample | Pages | Marks | Statistic | Value | Low | High |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ZL | All | 174 | 1664 | D | -0.0112 | -0.0487 | +0.0276 |
| ZL | All | 174 | 1664 | Pooled | -0.0032 | -0.0215 | +0.0159 |
| ZL | A | 100 | 462 | D | +0.0052 | -0.0652 | +0.0720 |
| ZL | A | 100 | 462 | Pooled | -0.0070 | -0.0399 | +0.0256 |
| ZL | B | 72 | 1199 | D | -0.0169 | -0.0646 | +0.0258 |
| ZL | B | 72 | 1199 | Pooled | -0.0014 | -0.0231 | +0.0201 |
| GC | All | 174 | 1686 | D | -0.0173 | -0.0540 | +0.0201 |
| GC | All | 174 | 1686 | Pooled | -0.0201 | -0.0383 | -0.0000 |
| GC | A | 100 | 384 | D | -0.0184 | -0.0840 | +0.0473 |
| GC | A | 100 | 384 | Pooled | +0.0202 | -0.0133 | +0.0529 |
| GC | B | 72 | 1298 | D | -0.0169 | -0.0593 | +0.0236 |
| GC | B | 72 | 1298 | Pooled | -0.0311 | -0.0506 | -0.0093 |

### Marks per gap on paragraph-final lines, same exchange

| Reading | Lines | Sample | Marks | Expected | Ratio | Low | High | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL | all-final | All | 279 | 254.6 | 1.096 | 0.992 | 1.203 | 0.0893 |
| ZL | all-final | A | 69 | 58.3 | 1.183 | 0.953 | 1.431 | 0.1240 |
| ZL | all-final | B | 209 | 195.3 | 1.070 | 0.955 | 1.187 | 0.2678 |
| ZL | page-bottom | All | 67 | 53.4 | 1.255 | 0.973 | 1.539 | 0.0441 |
| ZL | page-bottom | A | 35 | 26.1 | 1.341 | 0.950 | 1.756 | 0.0662 |
| ZL | page-bottom | B | 31 | 26.6 | 1.163 | 0.762 | 1.605 | 0.4154 |
| ZL | other-final | All | 212 | 201.2 | 1.054 | 0.922 | 1.176 | 0.4138 |
| ZL | other-final | A | 34 | 32.3 | 1.054 | 0.737 | 1.383 | 0.7724 |
| ZL | other-final | B | 178 | 168.6 | 1.056 | 0.921 | 1.187 | 0.4265 |
| GC | all-final | All | 342 | 302.4 | 1.131 | 1.026 | 1.229 | 0.0078 |
| GC | all-final | A | 47 | 39.6 | 1.188 | 0.852 | 1.527 | 0.2150 |
| GC | all-final | B | 293 | 261.9 | 1.119 | 1.012 | 1.227 | 0.0256 |
| GC | page-bottom | All | 58 | 43.7 | 1.329 | 1.035 | 1.655 | 0.0220 |
| GC | page-bottom | A | 27 | 17.5 | 1.541 | 1.002 | 2.075 | 0.0215 |
| GC | page-bottom | B | 29 | 25.2 | 1.152 | 0.787 | 1.563 | 0.4618 |
| GC | other-final | All | 284 | 258.8 | 1.097 | 0.976 | 1.207 | 0.0727 |
| GC | other-final | A | 20 | 22.0 | 0.907 | 0.527 | 1.272 | 0.6526 |
| GC | other-final | B | 264 | 236.7 | 1.115 | 0.997 | 1.235 | 0.0407 |

### Line length and marked lines by position, lines with two or more gaps

| Reading | Lines | Count | Mean-gaps | With-a-mark |
| --- | --- | --- | --- | --- |
| ZL | paragraph-final | 594 | 5.18 | 35.4% |
| ZL | other | 2974 | 7.67 | 42.8% |
| GC | paragraph-final | 629 | 5.94 | 35.9% |
| GC | other | 2929 | 8.10 | 36.6% |
