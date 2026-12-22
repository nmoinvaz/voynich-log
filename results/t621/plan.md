# T621 · Other line-end forms (#34 part 3)

Use ZL3b-n A and B together, T328 paragraph lines with its gap and word filters extended
to admit whole @nnn; codes as single glyphs. Keep ligature contents. Check the unextended
reader against T328 and a miniature with both codes, a drawing gap and a paragraph end.

Use T374 end positions and T375's centered excess, including smoothing and 500 permutations
of positions within each word head. Exclude paragraph ends. Screen every final glyph and
report @175; and @243; even if absent. Count final @175; after aii separately. Also test the
plume in the last word using one slot per ch/sh with the rest of the word fixed (other plumes
collapsed, slot index kept, T383 frame). Position is the word's end position. Compare ch
against sh. Interpret slots descriptively, since two slots can share a word.

| Decision per candidate | Rule from T375 |
|---|---|
| Line-end excess | Centered share ≥ .02 and z ≥ 5 |
| Also seen before drawing gaps | Line-end excess and gap z ≥ 3 |
| Line-end only or inconclusive at gaps | Line-end excess without gap replication |
| Below screen | Otherwise, with no inference of absence for rare forms |

Controls first. Shuffle positions within heads before planting (equivalent to shuffling marks
within heads). On this shuffled base neither rare code nor ch may pass the line screen.
Replace a random 10% of line endings with @175; and another disjoint 10% with @243;.
Convert every line sh to ch in the shuffled slot sample. All three must pass the line screen.
Use Random(621) and independent seeds for null draws. Run the recorded mutation removing
the plant and require the gate to fail. Stop before scoring on any control failure.
Report m as a reference. The screen tests common changes at the line end. It cannot
establish which glyph a rare sign replaces or that a particular reading is correct.
