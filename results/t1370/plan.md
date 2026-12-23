# T1370 plan: recount of T192

Written before any count. Sources read: issue 973, the T192 section of results/t184_192.md (lines 64 to 75), T192's row in tasks.csv and F194 in findings.csv.

## Parse

- Input: dl/ivtff/ZL3b-n.txt, read with UTF-8.
- Page headers give the Currier language ($L=A or $L=B). Pages with neither are left out.
- Loci of type P (any P subtype) only.
- A first line is a locus whose text holds `<%>`. All other P loci are non-first lines.
- Remove `<...>` comments and tags; `<->` and `<~>` separate words.
- `[x:y]` takes x. Braces are dropped and their letters kept (committed loader). A second run deletes `{...}` with its letters (loader as it may have run when T192 was logged).
- `.` and `,` separate words. A word holding anything but a to z is dropped.

## Counts, per language

- Gallows words: first-line tokens with p or f at any index past 0.
- Control words: first-line tokens with t or k at any index past 0.
- Swaps act on every occurrence in the word. p,f to t,k: p to t, f to k. p,f to k,t: p to k, f to t. Arbitrary: t to k and k to t at once.
- Known word: a type found on a non-first P line of the same language.
- Share: tokens whose result is known, over tokens.

## Deciding rows

Eight rows, each with its word count and share (16 values): for A and B, p,f to t,k; p,f to k,t; t,k arbitrary swap; t,k unchanged. Plus the call for A and B.

Every count matches exactly. Every share matches to the printed 0.1%. F194's repeated values are compared the same way.

Call: a language is variant-like if a p,f swap reaches at least 70% and beats the arbitrary swap by at least 15 points.

## Decision

supported if every deciding value matches and the call (neither language variant-like) follows. refuted if a deciding value fails under the reviewed code's convention, with a concrete case. undecided if a check cannot run. Unstated steps are settled by the reviewed code after the blind counts are pushed. If the values reproduce only with the old loader, judge under it and report the committed loader beside it.
