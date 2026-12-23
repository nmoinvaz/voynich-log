# T1281 · Counting Herbal A (#884)

Freeze this descriptive check before extracting any totals. Use voynich-log
`51e22cd08b5102134462dafde36a50370ecdb44d` and voynich-research
`816e49d80f5451d258511b551060feb070ea9d41`. The cached
`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` and the archive's
`voynich_20261028/data/ZL3b-n.txt` agree byte for byte. SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.

## Units

1. **r1.** Count each distinct ZL3b page header carrying both `$I=H`
   and `$L=A` once, including numbered panels as recorded. Keep the
   file line, quire and sheet. Do not infer tags for unmarked pages.
   Cross-check physical leaf assignments with the S90 methods and
   `research/2026-12-12-initiales-masquees/resultats/01-inventaire/split.json`.
   List disagreements without changing the sample.
2. **r2.** For those same pages use explicit whole-page counts of plant
   drawings in the research archive's atlas or corresponding surviving
   page inventories. Count two plants as two. Do not equate a broad
   region, a crop, a text tag or an example drawing with an exhaustive
   inventory. Give each settled count a source line and list all
   unresolved pages. If incomplete, report the settled subtotal and
   coverage. Leave the total unknown. Never silently fill a gap with one.
3. **r3.** Add two hypothetical pages per distinct missing physical leaf
   within any quire represented in r1, including mixed quires. Use ZL
   quire and sheet codes and documented collation. Require explicit
   evidence for each loss and quire. A numbering gap alone does not
   qualify. Exclude entire absent quires and missing leaves in other
   gatherings. List the two imputed sides separately. Neither their
   contents nor their language is known.

## Decision and checks

Use the maximum minus minimum of the three counts. Support if r1 is
97 and the span is at most 3. Refute if r1 differs from 97 by more
than 2 or the span exceeds 6. Otherwise leave undecided. If r2 is
incomplete, use only decisive refutations already forced by r1 or
the lower bound on the span from established counts. Never declare
support on incomplete evidence. The target of 98 in the comparison
herbal is supplied by the issue and is outside this census.

Check duplicate headers, mixed tags, a split page, a two-drawing page,
missing evidence, a duplicated loss, an excluded quire and decision
boundaries on fixtures. Run serially with the Python standard library,
in two new output directories. Compare every file byte for byte.
Retain file and line references, the page ledger, losses and decision
in `results/t1281/`. No plant identification or manuscript text reading.
