# T1460 plan: blind recount of T413a

Written before any T413a value was computed. Already seen: the IVTFF format, label locus
counts per transcription (ZL 1029 loci on 57 pages, IT2a 883 on 52), and page types.

## Read before the blind pass

`results/t413a/t413a.md`, T413's task row, F437 and issue #1063.

## Parse (own code, standard library only)

- Pages: header lines, in file order. `$I` is the illustration type, `$L` the language.
- Running text: loci of type P*. Labels: loci of type L*. C and R loci are unused.
- `<->` breaks words. Other `<...>` tags and comments are removed.
- `[a:b]` takes the first reading. `{...}` keeps its letters. Apostrophes are removed.
- `.` and `,` both break words. A word with any character outside a-z is dropped.
- Every word of a label locus is one label.

## Measures

- A label page has at least one label and n > 0 running words.
- L_lab: own = the label word is in the page's running text. other = share of n-word
  contiguous windows holding it, per other page of the same `$I` with at least n words,
  averaged over those pages. A label with no such page has no pool and is left out.
  L_lab = sum(own) / sum(other).
- L_txt: f = count of a word in all running text. For each running token of the label's page,
  cut a hole of 10 words on each side plus itself, clipped at the page ends. Its class is
  floor(log2(1+f')), f' being its count outside the hole. Tokens in the label's class
  (floor(log2(1+f))) are matched; failing that, the nearest class, lower first.
  own = the token's word is in the page outside the hole. other = the window share as above,
  with windows the size of the page without the hole. Both are averaged over matched tokens.
  L_txt = sum(own) / sum(other) over the same labels.
- R = L_lab / L_txt. Intervals: label pages resampled 10,000 times, percentile 2.5 and 97.5.
- Sets: A+B is all label pages, whatever `$L`; A and B by `$L`. "Within 3" keeps pool pages
  at most 3 places away in file order.
- Call: supported if R's low end > 1, refuted if its high end < 1, else undecided.

## Latin control

- `dl/bible/Latin.xml`, verses in order, lowercase a-z words, cut into pages with ZL's page
  order, types and running word counts. Each page gets as many labels as ZL has there.
- Negative: each label is a random running token of another page. Positive and descriptive:
  with probability .25 or .10 it is a random token of its own page instead.
- A control passes if the negative is not supported and the 25% plant is supported.

## Exploratory (T413a2, from F437's wording)

- Section draw: each label becomes a random running token of another page with the same `$I`.
- 10% plant: with probability .10 an own-page token instead.
- Mean L_lab over 1,000 draws, both transcriptions.

## Tolerances

| Value | Tolerance |
|---|---|
| Label, page and no-pool counts; calls; control outcomes; verdict | exact |
| L_lab, L_txt, R points, if the reviewed code computes them without draws | exact to 2 decimals |
| Points that rest on draws, all interval ends, control values, section draws, plants | 4·sqrt(SE_target² + SE_own²) + 0.005 |

SE_own is the standard deviation of the value over repeated seeds. SE_target is
SE_own·sqrt(own draws / target draws), with the draw count the reviewed code ran.
A p or share at 0 or 1 would use the pooled SE of the issue's rule; T413a reports none.

## Deciding rows

- Deciding: the Latin negative and 25% rows; ZL and IT2a A+B, A and B rows; the calls, control
  outcomes and verdict; F437's numbers that restate these.
- Checked, not deciding: the Latin 10% row, every "within 3" row, section draws and plants.

## Decision

Supported if every deciding value matches and the control outcomes and calls follow. Refuted if
one fails under the reviewed code's convention, with a concrete case. Undecided if a check
cannot run. Steps the report leaves open are taken from the reviewed code after the blind pass
is pushed, listed in `unstated.csv`, and judged under the code's convention.
