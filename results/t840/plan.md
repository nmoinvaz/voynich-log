# T840 · Where does the label count difference come from?

[Issue 443](https://github.com/nmoinvaz/voynich-log/issues/443), fixed at 21736271.
Use T409 (F433) and T764 (F875). No new test of closing glyphs.

| Quantity | Required |
|---|---:|
| ZL3b-n eligible label words | 1,072 |
| IT2a-n eligible label words | 945 |
| ZL minus IT | 127 |
| Minimum net gain from division for support | 64 |

Use T409's L loci in file order. Remove comments, take the first alternative,
read a drawing break as a dot, strip braces and other tags, and divide on
dots or commas. Each nonempty piece is raw. Discard pieces outside lowercase
a–z and then those shorter than two T409 glyphs. Reproduce the original L
inventories, including page, order and glyph tuples, via unedited T409.

Group by exact page and numeric locus. Classify once, in this order.

* Duplicate on either side, keeping the full sum on each side.
* Missing on one side.
* Empty or unreadable on either side after concatenating all raw pieces.
* Different readable concatenations.
* Identical nonempty readable concatenations.

For each class give gross eligible gains and losses per key and the net.
Reconcile eligible delta as raw delta less rejected material delta less
one-glyph delta. Only the last class counts toward D. Supported if D reaches
the table minimum, refuted otherwise. Keep a descriptive repeat excluding
a key if either file has a comma after cleaning. No inference of intent.

## Gate before comparing readings

Require exact inventory equality and a self-copy with zero differences in
all bins for each file. With Random(840) shuffle synthetic L records
independently, testing these signed contributions and their reversals.

| Trials | Division | Coverage | Expected forward call |
|---:|---:|---:|---|
| 20 | 80 | 47 | supported |
| 20 | 47 | 80 | refuted |

Require exact components, reversal and decisions in every trial. Include
one-glyph, duplicate, changed-stream, unreadable, empty, comma, marker and
alternative fixtures. Check a deliberately broken case. Commit the gate
before comparison. Stop on any discrepancy including failure of the real
totals to reconcile. Require byte-identical replay.

## Locator clarification before comparison

The initial inventory check stopped at `ValueError: unparsed L locus`.
Inspection of identifiers found two locator forms T409 omits.

| Reading | Key | Locator | Eligible in T409 |
|---|---|---|---:|
| ZL3b | fRos.110 | /L0 | 0 |
| IT2a | f89v2.26 | !Lf | 0 |

As agreed on #443 before any decomposition, record raw pieces and losses
at the locator step before applying word filters. Use only admitted records
for the main partition and D. An excluded side is missing when the other
reading admits that key. List both exclusions even when neither side has
an admitted record. Show a separate descriptive sensitivity admitting both
locators with the original cleaning and word filters. Stop if the exclusion
list differs. This preserves the original inventories and decision rule.
