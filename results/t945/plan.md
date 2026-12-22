# T945 plan: independent recount of T928's left-neighbor restriction

Script `scripts/t945_recount.py`, written from `results/t928/plan.md` and `README.md` and the T865 task row (parse sentence) only. T928's scripts are not read or imported until the recount is done.
Frozen before any word, type or L is counted.

## Hypothesis
T928's B statistics follow from its stated rule when recomputed without its code:

| Cell | X_common | X_rare | L |
|---|---|---|---|
| ZL3b-B | -.136 | -.023 | -.113 |
| IT2a-B | -.144 | -.023 | -.121 |
| ZL3b-A | -.075 | -.022 | -.053 |
| IT2a-A | -.054 | -.019 | -.034 |

Calls: below natural in all four (A info only). p_low .001, .001, .001, .002 (as read from T928's README).

## What favors it over the strongest alternative
The strongest alternative is that the plan under-specifies the parse, so a faithful reader of the plan gets other numbers. A match to the third decimal, from the plan alone and with its stated cell sizes, favors "the plan is enough". A mismatch under every parse reading in the grid below favors "the plan hides a step".

## Rule
Supported if every X_common, X_rare and L of the four cells reproduces within .005 (two decimals) and every call matches. Refuted if one fails under the reviewed code's reading of unstated steps, with a concrete case. Undecided if a check cannot run.
Reproduces means |mine - README| <= .005. The README's own values carry a 200-shuffle Monte Carlo mean (error about .001 in L), so .005 leaves margin.

## Parse (my reading, fixed now)
Files `ivtff/ZL3b-n.txt`, `IT2a-n.txt`. Pages in file order. Cell A or B from the page's `$L` header in each file itself. Pages with no `$L` (zodiac, astronomy, some others) and any other value are in no cell.

| Step | Reading R0 |
|---|---|
| Lines | locus type starting `P` (all of P0, P1, Pb, Pc, Pr, Pt); labels L*, rings R*, circles C* excluded |
| `<->` and `<~>` | word space (T865's stated parse) |
| other `<...>` (`<%>`, `<$>`, `<!...>`) | removed, no space |
| `[a:b]` | first branch `a` |
| `{...}` | braces dropped, letters kept |
| `@NNN;` | kept inside the word as written |
| `,` | word space |
| `'` | kept as a character |
| `?` | kept; words with `?` stay |
| `.` | word space; empty words dropped |
| Glyph units (cth, ckh, cph, cfh, ch, sh) | unused: the statistic works on whole-word strings |
| fRos | ZL3b's own `$L`; counted in a cell only if its page header gives A or B |

Parse check before any L: word counts per cell against the plan's 11,081 / 22,797 / 11,194 / 23,002. Alternates are tried only if R0 misses, in this order: comma as join; comma dropped with its neighbors split; apostrophe dropped; `[a:b]` second branch; drawing gaps removed. The first reading that matches all four sizes becomes the reading under review. If none matches, report which cell sizes move and carry the closest reading, labeled.
Sensitivity (reported, no call): each alternate's L for each cell.

## Statistic (as stated by T928)
Flat sequence of the cell's words in page order, one pair per adjacent positions, including across line and page breaks. Types ranked by count, ties by first appearance. For each of the top 300, the number of distinct types immediately before it. Common band ranks 1 to 20, rare band ranks 101 to 300 (inclusive). X_band = observed sum / null mean - 1. L = X_common - X_rare.
Null mean: exact, for a uniform shuffle of the cell's words. For types v != w with counts a, b over N words, P(no v directly before w) = sum_k (-1)^k C(a,k) C(b,k) k! (N-k)!/N!. For v = w, P(no w w) = sum_k (-1)^k Lah(b, b-k) (N-k)!/N!, with Lah(b, b-k) = C(b-1, b-k-1) b!/(b-k)!. The expected distinct-left count of w is the sum over v of one minus that. Checked against 200 Monte Carlo shuffles (seed `Random(f'945:{label}')`), which are the shuffle count T928 states. Exact is the number used for the verdict; Monte Carlo is the cross-check and its spread is reported.
A check on the exact formula: brute-force on a toy sequence (all permutations of 8 words) must match to 1e-12 before any manuscript number.

## Calls
T928's call needs the Bible reference (57 stretches at the cell's size) and p_low from 1,000 shuffles. Rebuilding the reference needs unstated language, verse and word steps and is outside the one-hour budget. Calls are checked as follows:
* p_low: 1,000 shuffles of the cell's words, (1 + number with L* <= L) / 1,001. Under the exact mean this depends on Monte Carlo draws; I say so.
* "Below natural" is judged against the README's printed Bible minimum (+.057 IT2a-B, +.059 ZL3b-B, -.014 IT2a-A, -.032 ZL3b-A) and q05, taken from the README, not recomputed. A call is a match if L is under that minimum and p_low <= .0025.
* The Bible side is therefore not independently checked. Reported as such; it limits the verdict only if the manuscript side already passes (then the verdict stays supported for the manuscript numbers and the Bible reference is listed as not rechecked).
* A-cell calls use the same rule; A's printed minima are negative, so A cells depend on L below those.

## Output
`checks.csv`: one row per check (cell, quantity, mine, theirs, diff, pass, locus). A failing case names the file and line of the first word or pair that diverges where one exists, else the plan or README line that states the number. `README.md`: verdict and the unstated-steps table, with the T928 code's convention added after the recount (reading the code only after all numbers are fixed).
Anything chosen after seeing results is exploratory.
