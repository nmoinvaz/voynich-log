# T1753 · Recount of T688 (issue #1359): plan

Written before any count. Read so far: issue #1359, t688 README and plan, t687
README and plan, finding F771, and directory listings and first lines of the data.

## Passes

1. Blind pass: the six Voynich readings only (ZL3b, IT2a, GC2a by section). The
   permitted documents do not say which files make up F1 to H13 or how they are
   read, so no manuscript count is possible blind.
2. After pass 1 is pushed: read the reviewed code (t688, t687 and what they
   import) for conventions, write them into my own script (no import of theirs),
   list each in unstated.csv and judge under them. Pass 1 values stay reported.

## Parse steps, pass 1

- IVTFF page header `$L=A` or `$L=B` gives the section. Page = folio header.
- Keep loci of generic type P. A paragraph runs from `<%>` to `<$>`.
  A continuing line is neither the first nor the last line of its paragraph.
- Delete `<...>` markup (a drawing break `<->` or `<~>` separates words). `[a:b]`
  takes `a`. Braces are removed, their letters kept. `@nnn;` is one glyph.
- `.` and `,` separate words. A word holding `?` is unreadable and dropped. A line
  whose first word is unreadable is dropped. No split-word fragment is removed.
- Length is the number of EVA characters (v101 characters in GC2a).
- Eligible: at least six retained words.

## Quantities

- Per text: population SD of length over all words of eligible lines. Drop first
  and last word. n interior words, x = i/(n-1). Least-squares slope of length/SD
  on x, averaged equally over lines.
- Page interval: 2,000 draws of whole pages with replacement, Random(663),
  2.5th and 97.5th percentiles.
- Null SD: sqrt(sum over lines of 12 V/(n+1)) / lines, V the population variance
  of the interior lengths in SD units.
- Thirds: x <= 1/3 and x >= 2/3 on the same coordinates.
- Shuffle control: Random(663) per text, 200 independent shuffles of each sorted
  interior; slope/null SD; pooled mean, pooled population variance, largest
  |text mean| * sqrt(200).
- Plant: first 20 shuffles, add -.2(x-.5), hit when the upper 95% endpoint is
  below zero; the text passes with at least 18.

## Tolerances

| Value | Tolerance |
|---|---|
| lines, pages, retained counts and lists | exact |
| mean slope, null SD, mean/null SD (exact) | half the last printed digit |
| page interval Low, High | 4*sqrt(2)*0.0598*B + half digit, B the SD of my 2,000 bootstrap means; 0.0598 = sqrt(.025*.975/2000)/.05844 |
| pooled shuffle mean, N draws | 4*sqrt(2/N) + half digit |
| pooled variance v | 4*sqrt(2)*v*sqrt(2/(N-1)) + half digit |
| largest text mean in SE, K texts | 4*sqrt(2)*s_K + half digit, s_K the SD of max of K absolute standard normals, by integration |
| plant hits of 20 | 4 SE of the difference in shares times 20, plus 0.5; pooled SE as in the issue when either share is 0 or 1 |
| plant minimum and maximum slope (20 draws) | 4*sqrt(2)*SD of my 20 planted means + half digit |
| plant highest upper endpoint | same as plant minimum, using my 20 upper endpoints |

Both runs are taken to use the draw counts the plans state; if the code ran
another count, the tolerance uses the code's count.

## Deciding rows

- Eligible lines of the 27 texts' retention: 17 manuscripts kept, D2, D3, D4 and
  P1 below 500.
- Lines, mean, Low and High of the six Voynich readings, and of B2 (the floor).
- B2 has the lowest mean among kept manuscripts.
- Gates: each candidate text passes the plant (>= 18), both ZL sections and at
  least 12 manuscripts pass, the shuffle control is inside T687's limits
  (|mean| <= .05, variance .9 to 1.1, every text mean <= 3.5 SE).
- Call for ZL A and ZL B: crowding if upper < 0 and < the lowest kept manuscript
  mean, flat if the interval holds zero, else between.

All other numbers (rest of the panel table, null SDs, thirds, T687's values) are
compared and reported but do not decide. A gate on a single draw is judged by the
hits tolerance above.

## Verdict

Supported if every deciding value matches and the gate outcomes and calls follow.
Refuted if one fails, with the case. Undecided if a check cannot run (a data file
missing, or a loader that cannot be rebuilt).
