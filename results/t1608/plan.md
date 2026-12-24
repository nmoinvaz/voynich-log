# T1608 plan: independent recount of T1402 (F1544)

Written before any count. Sources read: results/t1402/README.md, results/t153.md,
the T1402, T153 and T1399 rows of tasks.csv, F1544, F148, F149, F1481, issue #1211.
Data looked at for markup only: the head of the Dioscorides XML, its tag tally, and
the head of ZL3b-n.txt. No script of the reviewed tasks has been opened.

## What is counted

1. Dioscorides words with and without footnotes; chapters; footnote share.
2. Each chapter's first word, its oddness, the odd share at chapter start against
   all other words, one-sided Fisher p, and the title and elsewhere hapax shares.
3. Voynich herbal rows (A, B, all): clean title words, odd and hapax shares at
   title and elsewhere, p.
4. The call of F149 under T153's rule.

## Method (blind pass)

- Footnotes: each outermost `<note ...>...</note>`, nested notes included, any
  type, becomes one space. `<add>` and `<del>` outside notes stay.
- Text: the `<body>` element, all other tags replaced by a space, NFD, combining
  marks dropped, lower case; a word is a maximal run of Greek letters. No
  rejoining of words hyphenated at line ends.
- Chapters: `div subtype="chapter"` elements holding at least one word. If that
  is not 834, the preface is left out of the chapter list and the count reported.
  First word: the first word inside the chapter.
- Oddness: letter-pair (bigram) model with word start and end, add-one smoothing,
  trained on all words of the same text; score = -log2 P(word) / (length + 1).
  Odd = score at or above the value at the top 5% of the text's tokens.
- Test: one-sided Fisher exact, odd at title against odd elsewhere. Elsewhere =
  all other words of the text.
- Voynich: ZL3b matched line by line to IT2a, all loci; `.` and `,` split words;
  first reading of `[a:b]`; glyphs ch, sh, cth, ckh, cph, cfh are one unit.
  Flags: alternative reading, braces (ligature), `@` code, comma beside the word,
  IT word differs (equal word counts, same position), IT word count differs.
  Clean = no flag. Herbal = `$I=H`, A and B by `$L`. Title word = first word of
  the page, kept only if clean. Elsewhere = the other clean words of those pages.
  One model and one 5% threshold over all words.
- Loaders: braces' letters kept (committed loader) and deleted (before T796) are
  both run. Each logged value is judged under the loader in force when that value
  was logged; the other loader's value is reported beside it.

Where the reviewed code, read after the blind pass is pushed, takes another
convention, that convention is judged and listed in unstated.csv.

## Tolerances (fixed now, not widened later)

- Counts (words, chapters, title words) match exactly.
- Shares and p values are exact calculations here (no draws). They match to the
  last printed digit (half a unit of it either way); 1.1e-15 means 1.05e-15 to
  1.15e-15.
- Should the reviewed code turn out to draw anything, that value matches within
  4 * sqrt(SE_target^2 + SE_own^2) plus half the last printed digit; with a p or
  share at 0 or 1 or the floor 1/(draws+1) in either run, both SEs are
  sqrt(pbar(1-pbar)/n), pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
- Values that depend on set order: hash seeds 0 to 4, judged by the spread.

## Deciding rows

| Row | Logged |
|---|---|
| words with footnotes | 169,889 |
| words without footnotes | 93,677 |
| chapters, both texts | 834 |
| chapter-first odd share without footnotes | 12.0% |
| odd share elsewhere without footnotes | 4.9% |
| p without footnotes | 1.1e-15 |
| Voynich herbal odd share at title | 12.1% |
| Voynich herbal odd share elsewhere | 5.0% |
| Voynich herbal p | .025 |
| F149 call without footnotes | refuted |

The with-footnotes figures (6.0%, 5.0%, p .11) and every other number in F1544
and T1402's README are compared where recounted, and do not decide. The other
eight tasks' values (T094, T154, T177, T179, T200, T215, T226, T228) are outside
this recount; checks.csv lists them as not recounted.

## Decision

T153's rule: the control passes if chapter-first words are odd more often than
the rest with p < .01; then part 2 stands only if the herbal row also has p < .01,
otherwise the call is refuted. supported if every deciding value matches and the
gates and the call follow; refuted if one fails, with a concrete case; undecided
if a check cannot run.

Note seen while reading: results/t153.md (58 title words, 12.1%, p .025) and F149
(59, 11.9%, p .028) print different Voynich rows.
