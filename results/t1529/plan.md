# T1529 plan: recount of T137 (first glyph by word position)

Written before any count.

## Read before this plan

- results/t135_137.md, results/t130_133.md, the T137, T130 and T1529 rows, F135.
- The quoted docstring of scripts/t135_137.py and of scripts/t130_133.py, nothing else
  of either. Neither states a counting step.
- A search of tasks.csv for "T137" also showed the T139 row. A search of findings.csv
  matched only F135 and later recount rows about other tasks.

## Blind parse (my reading where the rule is silent)

1. Transliteration: dl/ivtff/ZL3b-n.txt. Language from the page header $L (A or B).
2. Lines: paragraph loci only (locus type starting with P), in file order.
3. Text: drop <!...> comments; <-> and <~> break words; drop other <...> tags;
   [x:y] keeps x; braces dropped, their letters kept; drop apostrophes;
   an @nnn; code counts as one glyph.
4. Words: split on "." and ","; empty words dropped; a line with no word is dropped.
5. First glyph: cth, ckh, cph, cfh, ch, sh as one glyph each, else the first character.
6. Pair: two consecutive kept lines of one page. Position k counts a pair if both lines
   have at least k words. Share = pairs whose k-th words share the first glyph / pairs,
   pooled over the language.
7. Shuffle: line order permuted within each page, 200 draws, random.Random(1529).
   Shuffled share = mean of the draw shares. Ratio = real / shuffled.
8. p = (1 + draws with share <= real) / 201.

Sensitivity rows, not deciding: first character only; letters inside braces deleted;
pairs of two lines that do not start a paragraph.

## Deciding rows

For language A and B, positions 1 to 4, from the report table: real share (8), shuffled
share (8), ratio (8), p (8). From F135: the position 1 ratios and p, and the two ranges
of positions 2 to 4 (ends of each range). Then the call. The report prints no pair
counts, so pair counts are listed and not judged.

## Tolerances

- Real share: equal at the printed digit (0.1 percentage point).
- Shuffled share: 4*sqrt(se_t^2 + se_own^2) + 0.05 point. se = sd of draw shares /
  sqrt(draws). The target's sd is not printed, so my sd is used with its draw count.
- Ratio: the same with se of ratio = ratio * se(shuffled)/shuffled, + 0.005.
- p: 4*sqrt(se_t^2 + se_own^2) + 0.0005, se = sqrt(p(1-p)/n). If either p is 0, 1 or
  1/(n+1), both use pbar = (hits_t + hits_own + 1)/(n_t + n_own + 2). hits_t is
  recovered from the printed p with the formula the target's code used.
- Draw counts: 200 in the blind pass; then whatever the target's code ran.
- Ends of a range in F135: the minimum and maximum of my three ratios, with the ratio
  tolerance of the position that gives that end.

## Decision

supported if every deciding value matches and the call follows; refuted if one fails;
undecided if a check cannot run.

The call logged is that the vertical habit is refuted: it follows if no position 2 to 4,
in A or B, has ratio <= 0.8 with p < 0.01, and position 1 shows the avoidance (ratio
<= 0.8, p < 0.01, in A or B). The row's second clause (start-only if positions 2 to 4
are 0.9 to 1.1) is reported separately. The printed B position 2 ratio, 1.13, is already
outside that band on the report's own numbers; this is noted as a wording point, and a
value above the band is not avoidance.

## After the blind pass is pushed

Read scripts/t135_137.py and its imports, list each step where they differ from the
above in unstated.csv, and judge under the reviewed code's convention. If it reads
braces differently from the committed loader, report both.
