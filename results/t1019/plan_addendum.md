# T1019 plan addendum: the reviewed code's conventions for pass 2

Written after pass 1 was scored and stored (`pass1_*`, sha256 in `pass1_hashes.txt`), from reading `scripts/t918_run.py`
lines 1-142 and `scripts/t859_surprisal.py` line 28. Pass 2 adopts the convention in the right-hand column. Rows where
the two columns agree are listed because the plan leaves them unstated.

| # | step the plan leaves unstated | pass 1 (plan-literal, mine) | reviewed code | pass 2 |
|---|---|---|---|---|
| 1 | which glyphs are units | `ch`, `sh` only | `ch|sh|[a-z]`, so cth ckh cph cfh are not units | same |
| 2 | which half a group's first page joins | half 1 | half 1 (`seen[g] % 2`) | same |
| 3 | response regressed | D | D | same |
| 4 | column scaling | none | none | same |
| 5 | n used in the n columns | the half's own tokens | the half's own tokens | same |
| 6 | weight in the loss | w = sqrt(min) once | w once | same |
| 7 | glyph and pair counts are over | types, each once | types, each once | same |
| 8 | pair ties at rank 40 | alphabetical | `(-count, pair)` | pair tuple order |
| 9 | expected pages | exact integers | exact formula in lgamma floats | same formula, floats |
| 10 | header `$H=@` | kept as `@` | `\w+` fails, group key `None` | `None` |
| 11 | `[x]` with no colon | not resolved, word dropped | read as `x` | read as `x` |
| 12 | order of cleaning | gaps, tags, commas, `[a:b]`, braces | gaps, `[a:b]`, tags, braces, commas | the code's order |
| 13 | tally pages | every P line in the file | P lines on A and B pages | A and B pages |
| 14 | page with P lines but no kept word | not a page | not a page | same |
| 15 | locus mark set | any one character | `[@+*=~&]?` | the code's set |

Rows 10-13 and 15 touch only labels and the tallies in `reader.csv`; row 8 and 11 could in principle move a number.
Pass 2 is run once. Its numbers are the ones judged under the decision rule in `plan.md`.
