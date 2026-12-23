# T1381 plan: recount of T188 (issue #984)

Written before any pair or excess was computed. Sources read: the T188 section of
results/t184_192.md, T188's task row, finding F190, issue #984, and the raw data files.
Format inspection of ZL3b-n.txt (first lines, locus type tallies, inline tags) came first.

## Data

- `dl/ivtff/ZL3b-n.txt`, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
- `dl/bible/Latin.xml`, sha256 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31

## Parse steps (all are choices the report leaves open)

1. Pages with `$L=A` or `$L=B`. Loci whose type starts with P.
2. Delete `<!...>`, `<%>`, `<$>`. `<->` and `<~>` separate words.
3. `[x:y]` takes x. Braces are dropped and their letters kept. `@nnn;` stays as one symbol.
4. `.` and `,` both separate words.
5. A pair with a word containing `?` is dropped.
6. A paragraph starts at `<%>` and ends at `<$>`. A page change also ends it.
7. Within pairs: neighbors on one line. Across pairs: last word of a line with the first word of
   the next line in the same paragraph.

## Statistic

- MI: plug-in, in bits. Excess: MI(pairs) minus MI(pairs with second words shuffled).
- n = number of across pairs. 20 draws. Each draw: across = all n pairs, one shuffle; within = n
  pairs sampled without replacement, one shuffle.
- Excess = mean over draws. Ratio = mean excess across / mean excess within.
- Seeds: `random.Random("t1381-<text>")`. A 1000-draw run is reported for information only.

## Latin control

Words are letter runs of the lowercased verse text, in file order. The first N words, N = the
number of Voynich A plus B paragraph words, are wrapped into lines and paragraphs that copy the
Voynich A and B line word counts and paragraph shapes, in file order.

The report does not say how the control was cut, so this cut may miss its pair count. Variants,
information only: across pairs over any consecutive lines of a page (Voynich), and N = 60,000
(Latin, shapes cycled).

## Tolerances and deciding rows

| Row | Target | Tolerance |
|---|---|---|
| across pairs, Latin / A / B | 6,803 / 1,443 / 2,384 | exact |
| excess across, Latin / A / B | +.178 / -.001 / +.016 | 4*sqrt(2)*own SE + .0005 |
| excess within, Latin / A / B | +.163 / +.033 / +.058 | 4*sqrt(2)*own SE + .0005 |
| ratio, Latin / A / B | 1.09 / -.03 / .28 | 4*sqrt(2)*own SE + .005 |
| call: A and B ratio <= .5 and Latin >= .8 | lines are units | must follow |

All twelve values and the call decide. Own SE of an excess is sd/sqrt(20). SE_target equals own SE,
since both runs use 20 draws. The ratio SE is by the delta method, with independent arms.

## Decision rule (issue #984)

supported if every deciding value matches and the call follows; refuted if one fails under that
reading, with a concrete case; undecided if a check cannot run.

After the blind counts are pushed, T188's code is read. Each step this plan left open goes in
unstated.csv with its effect, and the numbers are judged under the code's convention.
