# T1410 plan, written before any count

## What is counted

For Currier A and Currier B in ZL3b (dl/ivtff/ZL3b-n.txt): token total, Zipf slope, Heaps exponent, and the language-like and generator-like calls. Language ranges and Timm values are taken as printed in results/t084_085.md. Nothing is read or decoded.

## Parse (first pass)

1. Page header `$L=A` or `$L=B` assigns every locus of the page. Pages without `$L` are skipped.
2. All locus types are kept, in file order.
3. `<->` and `<~>` split words. Every other `<...>` is removed.
4. `[a:b]` takes the first reading.
5. `{...}` keeps its letters. A declared variant deletes the braces with their letters, the loader the issue names.
6. `@nnn;` becomes one private character standing for that code.
7. Split on `.`, `,` and white space. Words holding `?` are dropped.

## Statistics

* Zipf: the first 10,000 tokens. Sort type counts in descending order. Least squares of ln f on ln r, ranks 10 to 1,000 inclusive.
* Heaps: V(N) is the number of types in the first N tokens, N = 1,000, 2,000, ... up to the smaller of 20,000 and the stream length. Least squares of ln V on ln N.
* Language-like: inside the five-language range. Generator-like: within 0.05 (slope) or 0.03 (exponent) of Timm and outside the range.

## Tolerances

No value is draw-based under this reading. Each value matches only to its last printed digit.

| Value | Target | Match |
|---|---|---|
| Tokens A, B | 11,232 and 23,039 | exact |
| Slope A, B (report) | -1.037 and -1.216 | rounds to 3 places |
| Slope A, B (F082) | -1.04 and -1.22 | rounds to 2 places |
| Exponent A, B (report) | 0.725 and 0.677 | rounds to 3 places |
| Exponent A, B (F083) | 0.73 and 0.68 | rounds to 2 places |
| Calls | language yes, generator no | exact |

If the reviewed code turns out to draw random samples, each drawn value matches within 4 * sqrt(SE_target^2 + SE_own^2) plus half the last printed digit. SE_target is own SE * sqrt(own draws / target draws), with the draw count the code ran.

## Deciding rows

All rows in the table above. Ranges, Timm rows and language rows do not decide.

## Decision

supported if every deciding value matches and the calls follow. refuted if one fails under this reading, with the reviewed code's convention for unstated steps. undecided if a check cannot run. If the values reproduce only with the braces-deleted loader, judge under it and report the other values beside them.
