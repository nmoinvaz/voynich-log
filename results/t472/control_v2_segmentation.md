# Control design v2: how well the T423 mdl segmenter finds the planted units

One replicate per row, line restart (script: a diag of `generate` + `blind_units`, same seeds as the diag in control_v1).
Strip = the six Naibbe tables of each role in a row (138 spellings), table k starts at floor(k*138/n) + phase.

| Layout | Text | Words split as planted | Blind units per word (1 / 2) | True unit types |
|---|---|---:|---|---:|
| A | original Naibbe | 0.926 | 5470 / 5724 | 390 |
| A | n=1 | 0.501 | 11045 / 149 | 67 |
| A | n=2 | 0.538 | 10609 / 585 | 133 |
| A | n=3 | 0.561 | 10331 / 863 | 198 |
| A | n=13 | 0.851 | 7017 / 4177 | 413 |
| B | original Naibbe | 0.945 | 12059 / 10937 | 396 |
| B | n=1 | 0.489 | 22927 / 69 | 68 |
| B | n=2 | 0.498 | 22709 / 287 | 135 |
| B | n=3 | 0.506 | 22519 / 477 | 200 |
| B | n=13 | 0.709 | 17671 / 5325 | 413 |

A word split wrong shifts every later position mod n in its line, paragraph or page. That is why blind detection falls with
the restart length (line > paragraph > page) and with fewer spellings per letter.
