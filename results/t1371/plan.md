# T1371 plan: recount of T109 and T115

Fixed before any count. Sources read: issue #974, the T109 section of results/t109_112.md, the T115 section of results/t113_116.md, the T109 and T115 rows of tasks.csv, F106 and F112 of findings.csv, and the first lines of the two data files (format only).

## Counts

- Voynich: dl/ivtff/ZL3b-n.txt. Page = folio header. Language = the header's $L (A or B); other pages are skipped.
- Line = one locus line whose locus type starts with P, in file order.
- Parse: remove `<->` as a word break, remove other `<...>`; `[a:b]` gives the first reading; `@nnn;` becomes one placeholder symbol; `?` and apostrophes are kept and removed respectively; `.`, `,` and blanks split words.
- Braces, two loaders, both run: "kept" deletes only the brace characters (the present loader); "deleted" removes `{...}` with its letters (the loader named by the issue as logged).
- Last word = last non-empty token. A line with no token is dropped.
- Dante: dl/verse/dante.txt between the Gutenberg START and END lines. Page = canto (heading `Cantica . Canto N`). Line = non-blank line under a heading; all-capital cantica titles are dropped. Words are lower-cased runs of letters; accented letters stay distinct.
- Glyph = one character. Final 2 = last two characters of the last word (the whole word if shorter). Final 1 = last character.
- Share at lag k = pairs (i, i+k) on one page with equal endings, over all such pairs, pooled over pages.
- Shuffle: 200 draws, each permuting line order within every page. Seed: Python random.Random(1371) per text and ending length.
- Shuffled = mean share over draws. Ratio = share / shuffled. p = (1 + draws with share >= real) / 201.
- T109: final 2, lags 1 to 3, Dante, A, B. T115: final 1, Dante lags 1 and 2, A and B lag 1.

## Tolerances

- Exact values (real shares): equal at the printed digits.
- Draw-based values: |target - own| <= 4*sqrt(SE_target^2 + SE_own^2) + half the last printed digit. Target and own draws are both 200, so SE_target = SE_own.
  - shuffled share: SE = sd of the draw shares / sqrt(200).
  - ratio: SE = ratio * SE(shuffled) / shuffled.
  - p: SE = sqrt(p(1-p)/200). Where either p is 0, 1 or the floor 1/201: SE = sqrt(pbar(1-pbar)/200), pbar = (hits_target + hits_own + 1)/402, hits = p*201 - 1.

## Deciding rows

- Every Share, Shuffled, Ratio and p cell of both report tables, and the numbers of F106 and F112 that restate them, under the judged loader.
- The two calls and the two Dante controls.
- The judged loader is "kept" if every deciding value matches under it, otherwise "deleted" if the logged values match under that one.
- Not deciding: the present-loader values quoted in the correction notes of F106 and F112 (compared with "kept" and reported).

## Decision

- T109 call: control passes if Dante lag 2 >= 1.5x; rhyme-like if A or B has a lag >= 1.3x with p < .01; refuted if every A and B lag < 1.1x; otherwise undecided.
- T115 call: assonance-like if A or B >= 1.2x with p < .01; refuted if both < 1.1x.
- supported if every deciding value matches and both calls follow (T109 undecided, T115 refuted); refuted if one fails, with the case; undecided if a check cannot run.
- A step the reports leave unstated takes the reviewed code's convention, read only after the blind pass is committed and pushed, and listed in unstated.csv.
