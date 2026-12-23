# T1380 plan: recount of T318

Written and committed before any count.

## Data and parse

- `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`. Own loader, standard library.
- Page header gives language `$L` (A or B) and section `$I`. Pages without A or B are skipped.
- Loci whose type is any `P` type (P0, P1, Pb, Pc, Pr, Pt). A paragraph opens at `<%>` and closes at `<$>` or at the page end.
- Line cleaning: remove `<!...>`; `[a:b]` takes `a`; `{xy}` keeps `xy`; `<->` and `<~>` separate words; other tags and `@nnn;` are removed. Split at `.` and `,`; keep only a-z in each word; drop empty words and empty lines.
- Second reading, computed beside it: `{...}` deleted with its letters (the loader before T796).
- First line of each paragraph is dropped. Lines keep their paragraph index (1 = 2nd line).

## Measure

- First glyph: longest of `cth ckh cph cfh ch sh`, else one letter.
- Pairs: lines i and i+1 (lag 1), i and i+2 (lag 2), same paragraph, first glyphs differ, Levenshtein distance of the two first words (EVA letters) > 2. The filter is reapplied to every draw.
- MI: plug-in mutual information in bits of the two first glyphs.
- Stratum: (section, paragraph index capped at 5, last-line flag), within one language.
- Null: first words permuted within strata over all paragraphs, 500 times, `random.Random(0)`.
- z1 = (MI1 - null mean) / null SD (population SD). zd = the same for MI1 - MI2.
- Position-only control: every first word drawn with replacement from its stratum, `random.Random(seed)`, seeds 1 to 5, then scored as the manuscript.
- Planted rows: not computed, taken as printed.

## F321 exploratory numbers (never deciding)

Consecutive lines (first line dropped), no pair filter, same null. z of MI for: first glyph i to first glyph i+1; last glyph of line i, last glyph of its first word, first glyph of its second word, each to first glyph i+1; first glyph i to first glyph of line i+1's second word. Cell counts and null means for the listed glyph pairs. In-line ratios: adjacent words of a line, observed over independent expectation of the first-glyph pair.

## Tolerances

- Exact counts and MI of the manuscript: must match to the last printed digit.
- Manuscript z1 and zd: 4 * sqrt(2) * sqrt((1 + z^2/2) / 500) + 0.005, z being the recount's value.
- Position-only rows (pairs, MI, z1, zd): the value depends on the redraw. SE = SD of that value over 100 further redraws (seeds 1000 to 1099), each with 500 null draws; SE_target = SE_own. Tolerance = 4 * sqrt(2) * SE + half the last printed digit (0.5 for pairs, 0.00005 for MI, 0.005 for z).
- F321 max control z1 1.60: the z1 tolerance of the control row, largest of the two languages.
- F321 z values: as the manuscript z. Cell means: 4 * sqrt(2) * SD/sqrt(500) + 0.05. Cell counts: exact. Ratios and the range "-1.9 to 1.6": exact to printed digit, the range ends with the control z1 tolerance.
- No value here is a p or share.

## Deciding rows and rule

Deciding: Voynich A and B (pairs, MI, z1, zd); the ten position-only rows (pairs, MI, z1, zd) and each recounted seed's z1 < 3.0; F321 max control z1. The call follows if Voynich z1 >= 3.0 in A or B and every recounted control z1 < 3.0, planted rows taken as printed.

Supported if every deciding value matches and the call follows. Refuted if one fails, with the concrete case. Undecided if a check cannot run. If the logged values reproduce only with `{...}` deleted, judge under that reading and report the other beside it. Unstated steps are settled by the reviewed code, read only after these counts are committed, and listed in `unstated.csv`.
