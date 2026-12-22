# T758 · Lexical doubt odds with and without length bins

## Pooled estimates

| Variant | Reader | Common-marks | Common-gaps | Common-rate | Never-marks | Never-gaps | Never-rate | MH | Low | High | Empty | Infinite |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | ZL | 564 | 1124 | 0.501779 | 1390 | 27084 | 0.051322 | 4.999295 | 4.110927 | 5.968654 | 0 | 0 |
| a | GC | 885 | 1929 | 0.458787 | 858 | 27765 | 0.030902 | 6.047939 | 5.209102 | 7.058595 | 0 | 0 |
| b | ZL | 564 | 1124 | 0.501779 | 1390 | 27084 | 0.051322 | 1.852730 | 1.466687 | 2.396534 | 0 | 0 |
| b | GC | 885 | 1929 | 0.458787 | 858 | 27765 | 0.030902 | 2.295347 | 1.884216 | 2.860040 | 0 | 0 |
| c | ZL | 580 | 1153 | 0.503036 | 1387 | 27148 | 0.051090 | 1.887545 | 1.477196 | 2.421076 | 0 | 0 |
| c | GC | 912 | 2047 | 0.445530 | 831 | 27537 | 0.030178 | 2.226976 | 1.850964 | 2.752526 | 0 | 0 |

Decision — length explains part.

## Ladder

| Step | Strata | Length-bins | Word-list | ZL | ZL-low | ZL-high | GC | GC-low | GC-high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T749 | page by pair | no | own | 4.585509 | 3.637353 | 5.956371 | 6.500267 | 5.305353 | 8.215889 |
| a | section by pair | no | own | 4.999295 | 4.110927 | 5.968654 | 6.047939 | 5.209102 | 7.058595 |
| b | section by pair | yes | own | 1.852730 | 1.466687 | 2.396534 | 2.295347 | 1.884216 | 2.860040 |
| c | section by pair | yes | IT2a | 1.887545 | 1.477196 | 2.421076 | 2.226976 | 1.850964 | 2.752526 |

## Share of the drop

| Reader | T749 | a | b | Drop-in-log | Strata-part | Length-part | Length-share |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ZL | 4.585509 | 4.999295 | 1.852730 | 0.906241 | -0.086396 | 0.992637 | 1.095334 |
| GC | 6.500267 | 6.047939 | 2.295347 | 1.040959 | 0.072126 | 0.968833 | 0.930712 |

## Contributions

| Variant | Reader | Pages | Strata | Positive-ad | Positive-bc | Expected |
| --- | --- | --- | --- | --- | --- | --- |
| a | ZL | 206 | 181 | 55 | 57 | 287.561267 |
| a | GC | 206 | 179 | 61 | 60 | 506.329973 |
| b | ZL | 206 | 923 | 84 | 81 | 515.706159 |
| b | GC | 206 | 980 | 114 | 97 | 804.345152 |
| c | ZL | 206 | 925 | 89 | 84 | 529.469355 |
| c | GC | 206 | 973 | 120 | 106 | 829.959728 |

## Comparable gaps, added after the result

| Variant | Reader | Common-gaps | Common-comparable | Never-gaps | Never-comparable |
| --- | --- | --- | --- | --- | --- |
| a | ZL | 1124 | 1121 | 27084 | 12826 |
| a | GC | 1929 | 1926 | 27765 | 14051 |
| b | ZL | 1124 | 882 | 27084 | 1620 |
| b | GC | 1929 | 1533 | 27765 | 2210 |
| c | ZL | 1153 | 892 | 27148 | 1568 |
| c | GC | 2047 | 1712 | 27537 | 2023 |

A gap is comparable when its stratum holds both common and never-seen joins.
