# T1321 plan: recount of T375's corrected line-end letter forms (issue #924)

Written before any count.

## Inputs
- `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
- `~/Source/voynich-log/dl/ivtff/IT2a-n.txt`, sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5
- Read so far in results/t375/: the two corrected reports only. From the ledgers: T375's task row, F391,
  and, printed by the same search, rows F383, F388, F467, F738, F904, F1095, T621, T1208, which quote
  T375 numbers. No t374 or t375 script or other output has been opened.

## Parse (blind first pass, most natural reading)
1. Locus lines `<page.n,xP..> text` whose locus type starts with P (running text). Labels, circles, radial text are out.
2. A paragraph starts at `<%>` and ends at `<$>`.
3. Drop `<!...>` comments, `<%>`, `<$>`. `[a:b]` takes the first reading. Braces are removed, their content kept.
4. `<->` is a stem gap. Other `<...>` tags are dropped. `.` and `,` both separate words.
5. A word with anything but a-z (`?`, `@nnn;`, apostrophe) is unreadable. It keeps its place in the line but is not counted.
6. Glyphs: cth, ckh, cph, cfh, ch, sh, otherwise one EVA letter. Final glyph g, rest h (may be empty).

## Positions
- Line-end: last word of a line, except the line that ends a paragraph.
- Line-start (report only, exploratory): first word, except the line that starts a paragraph.
- At stems: the word just before a `<->` (start side: just after).
- Mid-line: neither first nor last in the line and not next to a `<->`.

## Statistic
- Only position tokens whose rest h occurs mid-line are used; n is their number.
- Raw excess of g = (position tokens ending in g - sum over position tokens of P_mid(g | h)) / n.
- Null: within each h, pool position and mid-line tokens and redraw which are at the position.
- Excess = raw - null mean. z = excess / null sd.
- Start side: the same with first glyph and rest.
- Gap correlation: Pearson r over all glyphs of line excess against stem excess;
  rep z = (r - mean) / sd of r between the line excess and each centered stem null vector.

## Draws and tolerances
- 20 batches of 500 draws, fixed seeds. The recount value uses all 10,000 draws.
- Monte Carlo SE of a value = sd over the 20 batches of that value computed from one batch of 500
  (the size T375 used).
- Draw-based value (excess, z, r, rep z) passes if |T375 - recount| <= 3 SE + half a unit of T375's
  last printed digit (the report's rounding).
- Exact values (token counts) match exactly. Shares computed without draws match at printed precision.

## Deciding rows (ZL3b and IT2a)
- Line-end and stem token counts.
- m: excess and z, line end and stems.
- r, l, o: line-end excess and z. y, g: line-end excess and z.
- r, d, y, n: stem excess (ZL, as in F391). y in IT2a: line-end excess and z, stem z (y is at the z 5 bar).
- The calls: forms are glyphs with line-end excess >= .02 at z >= 5; per transcription, supported if each
  form's stem z >= 3, refuted if no form, else undecided. T375 expects ZL undecided (form m, stem z 2.6)
  and IT2a supported (3.1); F391 states the joint result as undecided.
- Every other value in the reports and F391 is compared and listed as not deciding.
- Out of scope: Latin and planted controls, the undo check. Pairings are exploratory in T375 and are
  compared after its code is read, as the report does not define them.

## Verdict rule
supported if every deciding value matches and both calls follow (a line-end form exists; its recurrence
before stems is undecided); refuted if one fails under the reviewed code's convention, with a concrete case;
undecided if a check cannot run. Two runs must be byte-identical.
