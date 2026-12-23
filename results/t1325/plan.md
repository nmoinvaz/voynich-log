# T1325 plan: recount of T377 (paragraph-end letter forms)

Written before any count. Sources read so far: issue #928, results/t377 (the two reports and
done.txt), T377's tasks.csv row and F385. No T377 or T375 script or log opened.

## Data

`dl/ivtff/ZL3b-n.txt` and `dl/ivtff/IT2a-n.txt`; sha256 printed by the run.
T377's reports name `voynich_20261028/data/`, so the files may differ. An exact-count miss
checks this first.

## Parse steps

1. Keep locus lines whose locus type starts with `P` (paragraph text).
2. Drop inline comments `<!...>`. A line holding `<$>` ends a paragraph.
3. `<->`, `.` and `,` split words. Other `<...>` tags are removed.
4. `[a:b]` takes the first reading. Braces and `'` are removed.
5. Positions are set on all words. A word with any character outside a-z (`?`, `@NNN;`) is then
   dropped, and its neighbor does not take its position.
6. Glyphs: `cth ckh cph cfh ch sh` are one glyph each, otherwise one EVA letter. The last glyph
   is the outcome and the rest of the word is the head.
7. Page language is `$L` from the page header. `A+B` means every page, also those without `$L`
   (the report's A and B counts do not add up to A+B). `A` and `B` use their own pages only,
   for every word class.

## Word classes

* paragraph-final: last word of a `<$>` line.
* line-final: last word of any other paragraph-text line.
* mid-line: neither first nor last word of its line.

## Statistics

* Excess of glyph g at a class of N tokens: (tokens of the class ending in g minus the sum over
  them of p_h(g)) / N. p_h(g) is the share of g among mid-line words with head h.
* A head with no mid-line use gives p_h(g) = 0 and its tokens stay in N. The report's z values
  need a null mean away from zero (large excess at low z), which this gives.
* Null: within each head, pool class and mid-line tokens and redraw which are the class.
  z = (observed - null mean) / null sd. 5000 draws (T377: 500), fixed seeds.
* Line-end vector: the same excess for line-final words.
* r: Pearson correlation of the two excess vectors over every last glyph seen in the set.
* z of r: each null draw of the paragraph-final vector is correlated with the observed line-end
  vector. z = (r - mean) / sd of those.
* Form: excess >= .02 at z >= 5. Line-end forms: z of r >= 3 and each form has line-end
  excess >= .02.

## Tolerances

* Exact counts (paragraph-final tokens): equal.
* Deterministic values (excess, r): equal after rounding to the printed digits.
* Draw-based values (z, z of r): issue rule, |diff| <= 4 sqrt(SE_t^2 + SE_o^2) + half the last
  printed digit. SE of a z from n draws is sqrt((1 + z^2/2) / n), with my z; n = 500 for T377,
  5000 for mine. This column decides.
* The coordinator's message asks for 3 Monte Carlo standard errors from my own draws, which
  differs from the issue rule. It is reported in a second column, as
  |diff| <= 3 SE (at 500 draws) + half digit. It does not decide, and any split is flagged.
* "deficits o, l, r at z -3.5 to -4.0": the three largest deficits are o, l, r as a set, and each
  z matches its ZL3b report value.

## Deciding rows

ZL3b A+B: paragraph-final tokens 559; m excess +.077 and z 14.4; y excess +.177 and z 3.4;
deficit set o, l, r and their three z; r +.89 and z 8.0. ZL3b A: m +.085, z 9.3. ZL3b B: m +.069,
z 10.8. IT2a A+B: m excess +.088, z 16.3, r +.90, z 8.8. The call: m is the only form in ZL3b and
IT2a A+B and it is described as a line-end form.

Other numbers in the two reports' Voynich rows are compared in checks.csv but do not decide.

## Not checked

The undo and pairing numbers of F385 (out of scope by the issue) and the Latin controls (not in the
issue's rebuild list; the hypothesis is the manuscript values). checks.csv lists them as not run.
The call is therefore checked for the manuscript part only.

## Decision rule (issue #928)

supported if every deciding value matches and the call follows; refuted if one fails under this
reading (or under the reviewed code's convention where the report leaves a step open), with a
concrete case; undecided if a check cannot run.
