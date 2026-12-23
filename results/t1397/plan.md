# T1397 plan: independent recount of T193 and T194

Written before any count. Sources read: the T193 and T194 sections of `results/t193_200.md`,
the T193 and T194 rows of `tasks.csv`, F195 and F196, issue #1000, and the ZL3b file format.
`scripts/t193_200.py`, its imports and its logs stay unread until the blind counts are pushed.

Data: `dl/ivtff/ZL3b-n.txt`, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.
Python 3.14 standard library, `-I -B`, one process, `nice -n 10`.

## Parse (P0 = primary reading)

1. Lines: loci whose type code starts with `P`. Page language is `$L` in the page header.
2. Comments `<!...>` and marks `<%>`, `<$>` removed. `<->` and `<~>` separate words.
3. `[x:y]` takes the first reading. `{...}` keeps its letters.
4. Words split on `.` and `,`. A word not all `a-z` is dropped (F196 states this).
5. A glyph is one EVA letter. The line-final word is the last word kept. Mid-line words are all
   kept words before it, pooled over both languages.
6. Paragraph: from `<%>` to `<$>`, reset at each page. The line holding `<$>` is paragraph-final.

## T193

7. Ending of a word: `iin` if it ends in `iin`, else its last letter. Stem: the word without the
   ending. Words with an empty stem are skipped.
8. `-m` tokens: line-final words ending in `m`. Other tokens: line-final words not ending in `m`.
9. A stem's forms: mid-line words whose stem (step 7) equals it.
10. `-iin` share of a set of tokens ending-group g (g = last letter of the stem): sum over tokens of
    the stem's mid-line `iin` count, divided by the sum of its mid-line form count.
11. Weighted difference: sum of n_g (share_m - share_other) over sum n_g, n_g = `-m` token count.
    A g with no share on either side is left out.
12. Call: refuted unless the weighted difference is >= +15 points.

## T194

13. `-m` lines: not paragraph-final, last word ends in `m`, at least one word before it.
    x = letters in the words before the last word.
14. m = mean, over every other non-paragraph-final line of the same paragraph (other `-m` lines
    included), of its letters before its last word. No such line: the `-m` line is dropped.
15. Columns: count, mean x, mean m, change = mean x / mean m - 1.
16. Sign-flip on d = x - m: two-sided, |sum of flipped d| >= |sum d|, 100,000 draws, seed 1397,
    p = (hits+1)/(draws+1). The second run uses the same seed.
17. Call per language: squeeze if change >= +5% and p < 0.01; filler if change <= -5%. Refuted if
    neither language is squeeze.

## Other readings

The unstated steps (1, 2, 3, 5, 7, 9, 10, 14, 15, 16) are also run under alternatives, listed in
`readings.csv`. P0 stays the primary blind reading whatever they show. After the blind push the
reviewed code is read, and the verdict is judged under its convention.

## Tolerances

- Exact (match to the last printed digit): T193 `-m` stem counts per g (496, 92, 29, 2, 2, 2, 1),
  both shares per g, each difference, the weighted difference -1.8; T194 line counts (146, 383),
  mean glyphs before (31.6, 44.4), other-lines means (30.8, 44.6), changes (+2.4%, -0.5%).
- Draw-based: the two p values (.0645, .3703). Match if |p_target - p_own| <=
  4 sqrt(SE_target^2 + SE_own^2) + 0.00005, SE_own = sqrt(p(1-p)/n_own) and
  SE_target = SE_own sqrt(n_own / n_target), n_target the draw count the target's code ran,
  taken when that code is read. Where either p is 0, 1 or 1/(n+1), both SEs use
  pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).

## Deciding rows

Every number printed in F195 and F196 decides:
F195: share for stems ending in a 33.6 and 36.1, weighted difference -1.8.
F196: A change +2.4% and p .065, B change -.5% and p .37.
F196's caveat numbers (B: 386 lines, p .18 with non-a-z words kept) are reported, not deciding.
The other table cells are compared and reported; a failure there is named in the README and does
not alone flip the verdict, unless it shows a table cell that the stated rules cannot produce.

## Decision

supported: every deciding value matches and both calls follow. refuted: a deciding value fails
under the judging reading, with a concrete case. undecided: a check cannot run.
