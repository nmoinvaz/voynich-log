# T709 · Exploratory word-count comparison

## Frozen T369 natural ranges

| Layout | Lower | Upper |
| --- | --- | --- |
| A | 0.078 | 0.229 |
| B | 0.070 | 0.178 |

## Two-reader reproduction

| Section | Class | ZL | GC2a |
| --- | --- | --- | --- |
| A | equal | 0.037 | 0.048 |
| A | unequal | 0.044 | 0.099 |
| B | equal | 0.049 | 0.052 |
| B | unequal | 0.042 | 0.074 |

## Three-way counts

| Section | ZL | Missing | Same | Differ | Same-to-differ | Differ-to-same |
| --- | --- | --- | --- | --- | --- | --- |
| A | 1557 | 0 | 850 | 707 | 158 | 31 |
| B | 2467 | 1 | 1110 | 1356 | 145 | 39 |

## Paired page estimates

| Section | Class | Pages | Reading | Lines | Words | R | Low | High |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | agree | 112 | ZL | 850 | 5464 | 0.015183 | -0.018052 | 0.048071 |
| A | agree | 112 | IT2a | 850 | 5523 | 0.014407 | -0.024157 | 0.050295 |
| A | agree | 112 | GC2a | 849 | 5376 | 0.025985 | -0.011459 | 0.061502 |
| A | differ | 113 | ZL | 707 | 5730 | 0.055829 | 0.016591 | 0.078206 |
| A | differ | 113 | IT2a | 707 | 5558 | 0.037785 | 0.000130 | 0.066644 |
| A | differ | 113 | GC2a | 707 | 5845 | 0.096122 | 0.071510 | 0.123340 |
| B | agree | 82 | ZL | 1109 | 9634 | 0.041723 | 0.027748 | 0.053592 |
| B | agree | 82 | IT2a | 1110 | 9682 | 0.041840 | 0.027689 | 0.053420 |
| B | agree | 82 | GC2a | 1108 | 9571 | 0.044854 | 0.030990 | 0.056314 |
| B | differ | 82 | ZL | 1356 | 13351 | 0.050567 | 0.038745 | 0.061657 |
| B | differ | 82 | IT2a | 1356 | 13115 | 0.045115 | 0.030700 | 0.055867 |
| B | differ | 82 | GC2a | 1356 | 14636 | 0.074664 | 0.062778 | 0.089056 |

## Paired differences

| Section | Class | Difference | R | Low | High |
| --- | --- | --- | --- | --- | --- |
| A | agree | IT2a−ZL | -0.000777 | -0.020813 | +0.018938 |
| A | agree | GC2a−ZL | +0.010802 | -0.009009 | +0.031453 |
| A | differ | IT2a−ZL | -0.018044 | -0.042522 | +0.015983 |
| A | differ | GC2a−ZL | +0.040294 | +0.021241 | +0.078707 |
| B | agree | IT2a−ZL | +0.000117 | -0.005956 | +0.005481 |
| B | agree | GC2a−ZL | +0.003132 | -0.003245 | +0.009274 |
| B | differ | IT2a−ZL | -0.005452 | -0.015447 | +0.001858 |
| B | differ | GC2a−ZL | +0.024097 | +0.015674 | +0.035419 |

Exploratory decision in A — spacing-dependent.

## Differing lines by reading pair

| Section | From | To | Total | Exact | Changed | Split | Merge | Complex |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | ZL | IT2a | 707 | 395 | 250 | 75 | 186 | 19 |
| A | ZL | GC2a | 707 | 367 | 271 | 192 | 102 | 20 |
| A | IT2a | GC2a | 707 | 360 | 298 | 251 | 80 | 21 |
| B | ZL | IT2a | 1356 | 764 | 394 | 155 | 285 | 18 |
| B | ZL | GC2a | 1356 | 719 | 604 | 693 | 62 | 69 |
| B | IT2a | GC2a | 1356 | 747 | 674 | 852 | 41 | 75 |

## Final glyphs of split parts

| Section | From | To | Event | End | Glyph | Count |
| --- | --- | --- | --- | --- | --- | --- |
| A | IT2a | GC2a | merge | internal | l | 24 |
| A | IT2a | GC2a | merge | internal | o | 20 |
| A | IT2a | GC2a | merge | internal | y | 18 |
| A | IT2a | GC2a | merge | internal | r | 8 |
| A | IT2a | GC2a | merge | internal | d | 4 |
| A | IT2a | GC2a | merge | internal | s | 3 |
| A | IT2a | GC2a | merge | internal | a | 1 |
| A | IT2a | GC2a | merge | internal | ch | 1 |
| A | IT2a | GC2a | merge | internal | n | 1 |
| A | IT2a | GC2a | merge | last | y | 26 |
| A | IT2a | GC2a | merge | last | n | 20 |
| A | IT2a | GC2a | merge | last | l | 9 |
| A | IT2a | GC2a | merge | last | r | 7 |
| A | IT2a | GC2a | merge | last | m | 6 |
| A | IT2a | GC2a | merge | last | s | 5 |
| A | IT2a | GC2a | merge | last | d | 4 |
| A | IT2a | GC2a | merge | last | ch | 1 |
| A | IT2a | GC2a | merge | last | o | 1 |
| A | IT2a | GC2a | merge | last | sh | 1 |
| A | IT2a | GC2a | split | internal | o | 76 |
| A | IT2a | GC2a | split | internal | s | 36 |
| A | IT2a | GC2a | split | internal | l | 31 |
| A | IT2a | GC2a | split | internal | y | 28 |
| A | IT2a | GC2a | split | internal | d | 20 |
| A | IT2a | GC2a | split | internal | r | 20 |
| A | IT2a | GC2a | split | internal | t | 19 |
| A | IT2a | GC2a | split | internal | k | 11 |
| A | IT2a | GC2a | split | internal | ch | 3 |
| A | IT2a | GC2a | split | internal | e | 2 |
| A | IT2a | GC2a | split | internal | m | 2 |
| A | IT2a | GC2a | split | internal | f | 1 |
| A | IT2a | GC2a | split | internal | q | 1 |
| A | IT2a | GC2a | split | internal | sh | 1 |
| A | IT2a | GC2a | split | last | y | 79 |
| A | IT2a | GC2a | split | last | n | 53 |
| A | IT2a | GC2a | split | last | r | 46 |
| A | IT2a | GC2a | split | last | l | 34 |
| A | IT2a | GC2a | split | last | s | 16 |
| A | IT2a | GC2a | split | last | m | 8 |
| A | IT2a | GC2a | split | last | o | 7 |
| A | IT2a | GC2a | split | last | d | 4 |
| A | IT2a | GC2a | split | last | a | 1 |
| A | IT2a | GC2a | split | last | cth | 1 |
| A | IT2a | GC2a | split | last | sh | 1 |
| A | IT2a | GC2a | split | last | t | 1 |
| A | ZL | GC2a | merge | internal | o | 32 |
| A | ZL | GC2a | merge | internal | y | 28 |
| A | ZL | GC2a | merge | internal | l | 17 |
| A | ZL | GC2a | merge | internal | r | 10 |
| A | ZL | GC2a | merge | internal | d | 5 |
| A | ZL | GC2a | merge | internal | n | 3 |
| A | ZL | GC2a | merge | internal | t | 3 |
| A | ZL | GC2a | merge | internal | ch | 2 |
| A | ZL | GC2a | merge | internal | s | 2 |
| A | ZL | GC2a | merge | last | y | 34 |
| A | ZL | GC2a | merge | last | n | 23 |
| A | ZL | GC2a | merge | last | l | 15 |
| A | ZL | GC2a | merge | last | r | 8 |
| A | ZL | GC2a | merge | last | s | 7 |
| A | ZL | GC2a | merge | last | d | 5 |
| A | ZL | GC2a | merge | last | m | 5 |
| A | ZL | GC2a | merge | last | t | 3 |
| A | ZL | GC2a | merge | last | ch | 2 |
| A | ZL | GC2a | split | internal | o | 68 |
| A | ZL | GC2a | split | internal | l | 28 |
| A | ZL | GC2a | split | internal | y | 23 |
| A | ZL | GC2a | split | internal | s | 19 |
| A | ZL | GC2a | split | internal | d | 16 |
| A | ZL | GC2a | split | internal | t | 14 |
| A | ZL | GC2a | split | internal | r | 12 |
| A | ZL | GC2a | split | internal | k | 7 |
| A | ZL | GC2a | split | internal | ch | 3 |
| A | ZL | GC2a | split | internal | m | 1 |
| A | ZL | GC2a | split | internal | q | 1 |
| A | ZL | GC2a | split | last | y | 53 |
| A | ZL | GC2a | split | last | n | 51 |
| A | ZL | GC2a | split | last | r | 43 |
| A | ZL | GC2a | split | last | l | 23 |
| A | ZL | GC2a | split | last | s | 9 |
| A | ZL | GC2a | split | last | m | 4 |
| A | ZL | GC2a | split | last | o | 4 |
| A | ZL | GC2a | split | last | d | 3 |
| A | ZL | GC2a | split | last | a | 1 |
| A | ZL | GC2a | split | last | sh | 1 |
| A | ZL | IT2a | merge | internal | o | 57 |
| A | ZL | IT2a | merge | internal | y | 31 |
| A | ZL | IT2a | merge | internal | l | 21 |
| A | ZL | IT2a | merge | internal | r | 19 |
| A | ZL | IT2a | merge | internal | s | 19 |
| A | ZL | IT2a | merge | internal | d | 13 |
| A | ZL | IT2a | merge | internal | t | 8 |
| A | ZL | IT2a | merge | internal | ch | 4 |
| A | ZL | IT2a | merge | internal | k | 4 |
| A | ZL | IT2a | merge | internal | n | 4 |
| A | ZL | IT2a | merge | internal | sh | 2 |
| A | ZL | IT2a | merge | internal | f | 1 |
| A | ZL | IT2a | merge | internal | i | 1 |
| A | ZL | IT2a | merge | internal | m | 1 |
| A | ZL | IT2a | merge | internal | p | 1 |
| A | ZL | IT2a | merge | last | y | 64 |
| A | ZL | IT2a | merge | last | r | 30 |
| A | ZL | IT2a | merge | last | n | 29 |
| A | ZL | IT2a | merge | last | l | 28 |
| A | ZL | IT2a | merge | last | m | 10 |
| A | ZL | IT2a | merge | last | s | 9 |
| A | ZL | IT2a | merge | last | d | 7 |
| A | ZL | IT2a | merge | last | o | 5 |
| A | ZL | IT2a | merge | last | ch | 1 |
| A | ZL | IT2a | merge | last | cth | 1 |
| A | ZL | IT2a | merge | last | e | 1 |
| A | ZL | IT2a | merge | last | g | 1 |
| A | ZL | IT2a | split | internal | l | 25 |
| A | ZL | IT2a | split | internal | o | 20 |
| A | ZL | IT2a | split | internal | y | 13 |
| A | ZL | IT2a | split | internal | r | 12 |
| A | ZL | IT2a | split | internal | d | 2 |
| A | ZL | IT2a | split | internal | n | 2 |
| A | ZL | IT2a | split | internal | s | 1 |
| A | ZL | IT2a | split | last | y | 24 |
| A | ZL | IT2a | split | last | n | 15 |
| A | ZL | IT2a | split | last | l | 9 |
| A | ZL | IT2a | split | last | r | 9 |
| A | ZL | IT2a | split | last | d | 6 |
| A | ZL | IT2a | split | last | m | 6 |
| A | ZL | IT2a | split | last | o | 2 |
| A | ZL | IT2a | split | last | s | 2 |
| A | ZL | IT2a | split | last | g | 1 |
| A | ZL | IT2a | split | last | sh | 1 |
| B | IT2a | GC2a | merge | internal | l | 18 |
| B | IT2a | GC2a | merge | internal | y | 10 |
| B | IT2a | GC2a | merge | internal | o | 3 |
| B | IT2a | GC2a | merge | internal | r | 3 |
| B | IT2a | GC2a | merge | internal | k | 2 |
| B | IT2a | GC2a | merge | internal | n | 2 |
| B | IT2a | GC2a | merge | internal | d | 1 |
| B | IT2a | GC2a | merge | internal | e | 1 |
| B | IT2a | GC2a | merge | internal | m | 1 |
| B | IT2a | GC2a | merge | last | y | 22 |
| B | IT2a | GC2a | merge | last | r | 7 |
| B | IT2a | GC2a | merge | last | n | 6 |
| B | IT2a | GC2a | merge | last | l | 4 |
| B | IT2a | GC2a | merge | last | d | 1 |
| B | IT2a | GC2a | merge | last | m | 1 |
| B | IT2a | GC2a | split | internal | l | 229 |
| B | IT2a | GC2a | split | internal | o | 213 |
| B | IT2a | GC2a | split | internal | r | 160 |
| B | IT2a | GC2a | split | internal | s | 59 |
| B | IT2a | GC2a | split | internal | y | 56 |
| B | IT2a | GC2a | split | internal | d | 51 |
| B | IT2a | GC2a | split | internal | k | 28 |
| B | IT2a | GC2a | split | internal | t | 14 |
| B | IT2a | GC2a | split | internal | ch | 12 |
| B | IT2a | GC2a | split | internal | e | 9 |
| B | IT2a | GC2a | split | internal | a | 5 |
| B | IT2a | GC2a | split | internal | sh | 5 |
| B | IT2a | GC2a | split | internal | p | 4 |
| B | IT2a | GC2a | split | internal | m | 2 |
| B | IT2a | GC2a | split | internal | n | 2 |
| B | IT2a | GC2a | split | internal | q | 2 |
| B | IT2a | GC2a | split | internal | f | 1 |
| B | IT2a | GC2a | split | last | y | 297 |
| B | IT2a | GC2a | split | last | n | 236 |
| B | IT2a | GC2a | split | last | r | 123 |
| B | IT2a | GC2a | split | last | l | 120 |
| B | IT2a | GC2a | split | last | m | 25 |
| B | IT2a | GC2a | split | last | s | 17 |
| B | IT2a | GC2a | split | last | d | 16 |
| B | IT2a | GC2a | split | last | o | 15 |
| B | IT2a | GC2a | split | last | a | 1 |
| B | IT2a | GC2a | split | last | e | 1 |
| B | IT2a | GC2a | split | last | sh | 1 |
| B | ZL | GC2a | merge | internal | o | 18 |
| B | ZL | GC2a | merge | internal | y | 16 |
| B | ZL | GC2a | merge | internal | l | 12 |
| B | ZL | GC2a | merge | internal | d | 3 |
| B | ZL | GC2a | merge | internal | k | 3 |
| B | ZL | GC2a | merge | internal | r | 3 |
| B | ZL | GC2a | merge | internal | a | 2 |
| B | ZL | GC2a | merge | internal | p | 2 |
| B | ZL | GC2a | merge | internal | e | 1 |
| B | ZL | GC2a | merge | internal | m | 1 |
| B | ZL | GC2a | merge | internal | s | 1 |
| B | ZL | GC2a | merge | last | y | 25 |
| B | ZL | GC2a | merge | last | n | 10 |
| B | ZL | GC2a | merge | last | l | 9 |
| B | ZL | GC2a | merge | last | r | 7 |
| B | ZL | GC2a | merge | last | s | 4 |
| B | ZL | GC2a | merge | last | d | 2 |
| B | ZL | GC2a | merge | last | m | 2 |
| B | ZL | GC2a | merge | last | e | 1 |
| B | ZL | GC2a | merge | last | o | 1 |
| B | ZL | GC2a | merge | last | p | 1 |
| B | ZL | GC2a | split | internal | l | 213 |
| B | ZL | GC2a | split | internal | o | 172 |
| B | ZL | GC2a | split | internal | r | 116 |
| B | ZL | GC2a | split | internal | d | 45 |
| B | ZL | GC2a | split | internal | y | 36 |
| B | ZL | GC2a | split | internal | s | 31 |
| B | ZL | GC2a | split | internal | k | 25 |
| B | ZL | GC2a | split | internal | t | 12 |
| B | ZL | GC2a | split | internal | e | 11 |
| B | ZL | GC2a | split | internal | ch | 9 |
| B | ZL | GC2a | split | internal | n | 8 |
| B | ZL | GC2a | split | internal | a | 5 |
| B | ZL | GC2a | split | internal | p | 3 |
| B | ZL | GC2a | split | internal | sh | 3 |
| B | ZL | GC2a | split | internal | m | 2 |
| B | ZL | GC2a | split | internal | q | 2 |
| B | ZL | GC2a | split | last | y | 266 |
| B | ZL | GC2a | split | last | n | 185 |
| B | ZL | GC2a | split | last | l | 97 |
| B | ZL | GC2a | split | last | r | 94 |
| B | ZL | GC2a | split | last | m | 17 |
| B | ZL | GC2a | split | last | d | 13 |
| B | ZL | GC2a | split | last | o | 12 |
| B | ZL | GC2a | split | last | s | 5 |
| B | ZL | GC2a | split | last | ch | 1 |
| B | ZL | GC2a | split | last | e | 1 |
| B | ZL | GC2a | split | last | k | 1 |
| B | ZL | GC2a | split | last | p | 1 |
| B | ZL | IT2a | merge | internal | l | 67 |
| B | ZL | IT2a | merge | internal | o | 67 |
| B | ZL | IT2a | merge | internal | r | 51 |
| B | ZL | IT2a | merge | internal | y | 44 |
| B | ZL | IT2a | merge | internal | s | 22 |
| B | ZL | IT2a | merge | internal | d | 9 |
| B | ZL | IT2a | merge | internal | k | 6 |
| B | ZL | IT2a | merge | internal | t | 6 |
| B | ZL | IT2a | merge | internal | sh | 3 |
| B | ZL | IT2a | merge | internal | a | 2 |
| B | ZL | IT2a | merge | internal | ch | 2 |
| B | ZL | IT2a | merge | internal | e | 2 |
| B | ZL | IT2a | merge | internal | n | 2 |
| B | ZL | IT2a | merge | internal | p | 2 |
| B | ZL | IT2a | merge | last | y | 112 |
| B | ZL | IT2a | merge | last | n | 65 |
| B | ZL | IT2a | merge | last | r | 42 |
| B | ZL | IT2a | merge | last | l | 39 |
| B | ZL | IT2a | merge | last | s | 12 |
| B | ZL | IT2a | merge | last | m | 6 |
| B | ZL | IT2a | merge | last | o | 5 |
| B | ZL | IT2a | merge | last | d | 2 |
| B | ZL | IT2a | merge | last | e | 1 |
| B | ZL | IT2a | merge | last | k | 1 |
| B | ZL | IT2a | split | internal | l | 70 |
| B | ZL | IT2a | split | internal | y | 29 |
| B | ZL | IT2a | split | internal | r | 24 |
| B | ZL | IT2a | split | internal | o | 13 |
| B | ZL | IT2a | split | internal | n | 11 |
| B | ZL | IT2a | split | internal | d | 3 |
| B | ZL | IT2a | split | internal | s | 3 |
| B | ZL | IT2a | split | internal | k | 2 |
| B | ZL | IT2a | split | last | y | 79 |
| B | ZL | IT2a | split | last | n | 24 |
| B | ZL | IT2a | split | last | l | 17 |
| B | ZL | IT2a | split | last | r | 16 |
| B | ZL | IT2a | split | last | m | 7 |
| B | ZL | IT2a | split | last | d | 5 |
| B | ZL | IT2a | split | last | s | 4 |
| B | ZL | IT2a | split | last | g | 1 |
| B | ZL | IT2a | split | last | k | 1 |
| B | ZL | IT2a | split | last | o | 1 |
