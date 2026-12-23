# T1399 plan: recount of T177

Written before any count.

Sources read: issue #1002, the T177 row of tasks.csv, F179, and results/t177_183.md
(the file was printed whole, so the sections for T178 to T183 were also on screen).
No t177 script or other output has been opened.

## Data

- ZL3b: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt
- Latin: ~/Source/voynich-log/dl/bible/Latin.xml
- Dioscorides: ~/Source/voynich-log/dl/dioscorides/dioscorides.xml

## Parse steps (blind pass)

Voynich, pages with $L=A (set A) or $L=B (set B); one folio page is one page.

1. Skip lines starting with `#`. Take every locus of every type (paragraph, label, circle, radial).
2. Delete `<!...>` comments. Turn `<->` and `<~>` into a word break. Delete other `<...>` tags.
3. Replace `[x:y...]` by its first reading x.
4. Delete `{`, `}` and `'`, keeping the letters.
5. Break words at `.`, `,` and whitespace. Keep a word only if it is all a-z
   (drops words with `?` or an `@nnn;` code). Lowercase nothing else.

Latin: text of the `seg` elements in order. Lowercase; a word is a run of letters.

Dioscorides: text of `body` without `note` elements. NFD, drop combining marks, lowercase;
a word is a run of letters.

Both controls: first 60,000 words, cut into consecutive pages of 170 words; drop the last
partial page.

## Statistic

- Types with 20 or more tokens within the paged text of that set.
- Observed: number of pages containing the type.
- Expected: exact value under random placement of the n tokens among all N word slots,
  page sizes fixed: sum over pages of 1 - C(N - s, n) / C(N, n).
- Per type observed/expected; median over types (mean of the middle two if even).

## Deciding values and tolerances

| Value | T177 | Tolerance |
|---|---|---|
| Pages, A, B, Latin, Dioscorides | 114, 82, 352, 352 | exact |
| Types >= 20, A, B, Latin, Dioscorides | 89, 192, 411, 280 | exact |
| Median ratio, A, B, Latin, Dioscorides | .90, .87, .82, .89 | exact to 2 decimals |

F179's figures are the same medians and are checked against the same recount.
Timm (63, 82, .78) and Naibbe (204, 177, 1.01) are taken as printed and are not checked.

The medians are treated as exact values. If the reviewed code turns out to estimate the
expected count from random draws, they become draw-based: tolerance
4 * sqrt(SE_target^2 + SE_own^2) + .005, with D the draw count the code ran, SE_own the
standard deviation of the median over 200 independent D-draw estimates, and
SE_target = SE_own when own estimates also use D draws.

## Decision

Call by T177's rule: text-like if the Voynich median is no higher than the higher of Latin
and Dioscorides and both generators sit at least .05 above it. F179 calls it undecided.
The call follows if the recounted medians, with the printed generator values, give the same
result.

- supported: every deciding value matches and the call follows.
- refuted: a deciding value fails under the reviewed code's convention, with the case named.
- undecided: a check cannot run.

Any unstated step is settled by the reviewed code's convention, listed in unstated.csv, and
the values are judged under it. If the logged values need the loader as it ran when logged,
they are judged under it and the committed loader's values are reported beside them.

## After the blind pass, before the recount under review

The reviewed code was read. Its `spread` draws nothing: the expected count is the closed form
sum over pages of 1 - (1 - n/N)^s. It ran zero draws, so every deciding value is exact and
the draw-based tolerance applies to no row.
