# T1377 plan: recount of T217

Written before any count. Inputs read so far: issue #980, the T217 section of
results/t217_218.md (its view also showed the T218 table below it), T217's row in tasks.csv,
finding F215, and the head of ZL3b-n.txt. Model 3 is out of scope and taken as printed.

## Parse (blind pass)

1. ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt. Page language from `$L=A` or `$L=B` in the page
   header. Paragraph loci only (locus type starting with P). One locus is one line.
2. Remove `<!...>` comments. `<->`, `<~>`, `.` and `,` separate words. Remove other `<...>` tags.
   `[x:y]` takes x. Braces are dropped and their letters kept. Lowercase.
3. A word holding anything outside a-z (`?`, `@nnn;`, apostrophe) is removed from its line. The
   previous word is the previous kept word.
4. Glyph is one EVA letter. First glyph, stem (the rest, may be empty), previous word and its
   last letter. The first kept word of each line is not a token.
5. Cell is (stem, previous last glyph), kept at 10 or more tokens and 2 or more first glyphs.
6. Excess = sum over cells of (n/N) x plug-in MI in bits of (first glyph, previous word), less
   the mean of the same over 500 shuffles of first glyphs within each cell.
   p = (1 + shuffles >= observed) / 501. Share = excess / Latin excess.
7. Latin: dl/bible/Latin.xml, text of the `seg` elements in file order, lowercased, maximal
   a-z runs after removing accents. Cut into lines holding as many words as each B line
   (after step 3), from the start of the text. Dialect A, B and Latin each use the same counter.
   Pliny (dl/pliny) cut the same way is printed beside it as an alternative that decides nothing
   in this pass.

Seed: random.Random(980), one stream per text, reseeded per text.

## Tolerances

- Tokens in cells and cell counts: exact.
- Excess: |recount - logged| <= 4 sqrt(2) SE_own + half the last printed digit, where
  SE_own = sd of the 500 shuffled MI values / sqrt(500) (target draws are also 500).
- p: the logged 0.002 is the floor 1/501, so SE is pooled:
  pbar = (hits_target + hits_own + 1) / (500 + 500 + 2), each SE sqrt(pbar(1-pbar)/500),
  tolerance 4 sqrt(2) SE + half the last printed digit. hits_target = round(p x 501) - 1.
- Share (whole percent): SE = |share| sqrt((SE_v/excess_v)^2 + (SE_L/excess_L)^2),
  tolerance 4 sqrt(2) SE + 0.5 point.

## Deciding rows

Tokens, cells, excess, p and share for Latin, A and B (report table and F215), and the calls:
Latin excess > 0 with p < 0.01; B share <= 25% (junction-like); A share > 25% and < 75%
(over the junction bar, not syntax-like). Model 3 rows do not decide.

## Decision

supported if every deciding value matches and the calls follow; refuted if one fails under the
judged reading, with the concrete case; undecided if a check cannot run. Where the report or the
task row leaves a step unstated, the reviewed code's convention is read after the blind pass is
pushed, listed in unstated.csv, and the numbers are judged under it. If the logged values need
the loader as it ran when logged (letters inside {...} deleted), judge under that loader and
report the committed loader's values beside it.
