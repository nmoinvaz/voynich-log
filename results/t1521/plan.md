# T1521 plan: independent recount of T202

Written before any count.

## Count

For Voynich A, Voynich B, the Latin Bible and Timm's text: the number of page turns, the mean
Jensen-Shannon divergence (base 2, over word counts) between the last paragraph of page i and the
first of page i+1, the mean of that over 200 null draws, and p = (1 + draws <= observed) / 201.

## Parse

- Voynich: `dl/ivtff/ZL3b-n.txt`, pages in file order, paragraph loci (type P) only, a paragraph
  runs from `<%>` to `<$>`. Comments and markers removed, `[a:b]` takes a, braces dropped with their
  letters kept, `.`, `,` and drawing breaks split words, words with `?` dropped.
- Language `$L`, section `$I`, hand `$H`. A turn is two pages next to each other in file order, both
  in the language counted, with both paragraphs of 20 words or more.
- Null: for each turn, x uniform among pages of that language with page i's section and hand, y among
  those with page i+1's, both paragraphs 20 words or more, redrawn if x = y or x and y are adjacent.
- Latin: `dl/bible/Latin.xml`, all verses, lowercased letter runs, each book cut into pages of five
  40-word paragraphs, incomplete pages dropped, stratum = book.
- Timm: the non-`#` lines split on whitespace, pages cut the same way, one stratum.

## Tolerances

- Turns: exact. Observed means: exact at 3 decimals.
- Null means: 4 * sqrt(SE_target^2 + SE_own^2) + 0.0005, SE = sd of the draw means / sqrt(n). The
  target gives no sd, so its SE uses my sd and its draw count.
- p: the same with SE = sqrt(p(1-p)/n). Where either p is at 0, 1 or 1/(n+1), each SE is
  sqrt(pbar(1-pbar)/n), pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2).
- n is 200 unless the target code ran another count.

## Deciding rows

All of them: turns, observed, null mean and p for each of the four texts in the report table, and
the values F204 repeats.

## Decision

A gate is p < .01. supported if every deciding value matches, the Latin control passes, and the call
follows (A passes, B does not: undecided; Timm passes too). refuted if a deciding value or the
control or the call fails, with the case. undecided if a check cannot run.
