# T793 · Drawing-gap audit

Freeze [#396](https://github.com/nmoinvaz/voynich-log/issues/396) at 90db897c.
Read only the cached ZL files and all IVTFF editions in T783's manifest. Verify checksums.
No scores, model fits or ledger updates.

* Match exact folio panel and numeric locus, retaining the locus type. Inventory all
  in-line `<->` and `<~>` marks in their native script. Use T442's first alternative,
  remove comments and markup, retain brace contents. Count nonempty words to the left,
  including unreadable and numeric slots. Commas and periods divide words. Record edge
  marks separately. Give offsets on both the word and the native glyph sequence.
* On P loci compare literal `<->` for studies using that mark. Report both marks beside.
  Pair exact word offsets first. Match remaining offsets in order, then count losses
  and extras. Show where a changed offset has an identical native glyph stream and cut.
  A word offset change need not imply a different physical gap. Never translate alphabets.
* Freeze each unit on its ZL3b lines. First-gap studies require the first usable gap,
  even if a later mark would match. T730 requires an unsplit upper line. T772 uses
  the upper restart only. A required mark lost or moved on either member changes
  the pair once. Absence of a required line or a whole source without that mark
  is coverage. Report additions separately. Flag strictly above 5% of original units
  moved or lost. Keep the fraction among comparable units beside it.
* Trace T763 producers and subsequent findings through F883. Use recoverable input
  keys and label parent samples explicitly where filtering cannot be recovered.
  No claim about fitted subsets or the effect on estimates. Separate reference,
  screening, control and direct uses.
* Require synthetic checks for ordered residuals, offset drift due to spaces, alternate
  marks, missing lines, first gaps, unsplit upper lines, double changes and threshold.
  Reproduce T729's 616 ZL P loci with the literal mark, T328's 732 junctions,
  T763's 733 union with numeric codes and T721's 452 first-gap pairs before comparing.
  Check further archived sample sizes where available and inject deliberate failures.
