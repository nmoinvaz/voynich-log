# T1354: independent recount of T182 (B hands 2 and 3)

## Verdict: supported

Under the reviewed code's conventions every deciding value reproduces. Pages: hand 2 46, hand 3 28. Sections:
hand 2 H 20, B 19, T 4, C 3; hand 3 H 6, S 22. JS .275 (own .274966). Null mean .215 (own .2148, 200 draws and
20000 draws). p .005 (floor at 200 draws; 0 of 20000 null draws reach the observed JS). The call (p < .01, the
hands differ in word use) follows. No failing check.

The call depends on Monte Carlo draws only for the null mean and p. JS and the page and section counts are exact.
F184's own caveat (hand and section are confounded) is untouched and was not tested.

## Results

| Value | T182 | Own | Tolerance | Result |
|---|---:|---:|---|---|
| Hand 2 / hand 3 pages | 46 / 28 | 46 / 28 | exact | match |
| Hand 2 sections | H 20, B 19, T 4, C 3 | same | exact | match |
| Hand 3 sections | H 6, S 22 | same | exact | match |
| JS (bits) | .275 | .274966 | 3 digits | match |
| Null mean, 200 draws | .215 | .214835 | .0028 | match |
| Null mean, 20000 draws | .215 | .214807 (sd .00567) | .0021 | match |
| p, 200 draws | .005 | .004975 (floor) | floor to floor | match |
| p, 20000 draws | .005 | .00005 (floor) | .0205 | match |

Tolerances follow plan.md (4 sqrt(SE_t^2 + SE_o^2) + half the last digit, SE_t = own SE x sqrt(own draws / 200)).
An extra 200-draw run with the reviewed code's seed 5 gives null mean .2145, p .005 (exploratory, same match).

## Unstated steps (plan defect, not a failing check)

The report and task row do not fix these. The reviewed code's convention is in the last column.

| Step | My plan-only convention | Reviewed code | Effect |
|---|---|---|---|
| Which lines count | every locus line (labels, ring text too) | paragraph loci only (`P\w?`), t130_133.py:15 | part of the JS shift below |
| Which tokens count | any string between separators | only `[a-z]+` words, so words with `?`, `'` or digits drop, t130_133.py:20 | part of the shift below |
| Separators | `.` and `,` | `.`, `,` and `<->` | small |
| `[a:b]` | first alternative | first alternative, t130_133.py:17 | none (alt b gives .2846 vs .2839) |
| `{..}` | inner text | inner text | none |
| Glyph units (cth ckh cph cfh ch sh) | not used, whole string | tuple of glyph units | none, mapping is one to one |
| JS log base | bits | bits (log2), t156_161.py:100 | nats would give .1968, not .275 |
| Pooling | pooled counts per hand | pooled counts | none |
| p formula | (1+hits)/(1+draws) | (1+hits)/201, t177_183.py:121 | none |
| Null | shuffle 74 pages | shuffle pooled page list, seed 5, state carried over draws | none |

Under my plan-only convention (all locus lines, any token) JS is .2839 and the null mean .2268 (20000 draws).
Both miss the report by more than the tolerance, with p still at the floor. The 0.009 JS shift comes from the first
two rows together. I did not separate them. A reader following only the report cannot get .275 without the line
and token filters. The report should state them.

Page counts need no step beyond the headers: 83 B pages carry `$L=B`; 82 have paragraph words. All 74 hand 2 and
hand 3 pages are in both sets.

## Files

- plan.md (written before any count)
- counts_first.csv (plan-only convention, written before the reviewed code was read)
- counts_convention.csv (reviewed conventions, own code)
- checks.csv
- scripts/t1354_recount.py, scripts/t1354_convention.py

Reviewed code was read only after counts_first.csv existed. Not imported or run. The two scripts were run twice
and the outputs compared byte for byte (see below).

Two runs of each script were byte-identical (cmp).
