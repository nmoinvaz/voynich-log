# T1776 exploratory check: merge the variant glyphs, then compare with words

**Exploratory.** Run by the coordinator on 2026-12-24 after the user asked to merge the junction
variants before any reading. ZL3b, Latin and Italian values were seen before T1776's rule was written.

Command, from the ledger root: `python3 -B scripts/t1776_explore.py "$PWD"`

* Units as T1768's loader; 11,000 tokens per text, lines of 9 words for the Bibles.
* Merges, fixed before any value: drop the first glyph, the last glyph, or both (T225's core, a1 b1),
  only from words of 3 or more glyphs. "Core twins" also collapses a run of one doubled glyph
  (`ee`, `ii`, `ll` and so on) and reads `sh` as `ch`, before cutting.
* Link: mutual information between neighboring tokens in a line, minus its mean over 5 shuffles.

| text | merge | types | one-off types | link to neighbor, bits |
|---|---|---:|---:|---:|
| Voynich ZL A | none | 3169 | 69% | 0.10 |
| Voynich ZL A | first glyph merged | 1972 | 66% | 0.16 |
| Voynich ZL A | last glyph merged | 2386 | 67% | 0.12 |
| Voynich ZL A | both merged | 1410 | 62% | 0.16 |
| Voynich ZL A | both + core twins merged | 1175 | 59% | 0.16 |
| Voynich ZL B | none | 2529 | 68% | 0.17 |
| Voynich ZL B | first glyph merged | 1652 | 64% | 0.21 |
| Voynich ZL B | last glyph merged | 2047 | 65% | 0.19 |
| Voynich ZL B | both merged | 1275 | 63% | 0.22 |
| Voynich ZL B | both + core twins merged | 1036 | 62% | 0.26 |
| Latin | none | 2851 | 61% | 0.35 |
| Latin | first glyph merged | 2717 | 61% | 0.36 |
| Latin | last glyph merged | 2561 | 60% | 0.37 |
| Latin | both merged | 2358 | 60% | 0.34 |
| Latin | both + core twins merged | 2331 | 60% | 0.33 |
| Italian | none | 1936 | 54% | 0.73 |
| Italian | first glyph merged | 1809 | 54% | 0.73 |
| Italian | last glyph merged | 1656 | 53% | 0.70 |
| Italian | both merged | 1480 | 52% | 0.61 |
| Italian | both + core twins merged | 1441 | 53% | 0.58 |

## Reading

* The same merge removes 59 to 63% of Voynich types and 18 to 26% of Latin and Italian types.
* The link rises in the Voynich (A .10 to .16, B .17 to .26) and falls in Latin and Italian. In a
  language the edge letters carry grammar, so removing them loses word-to-word structure. In the
  Voynich, removing them uncovers some, as removing free spelling choices would.
* After merging, the one-off share is near Latin's, but the link is still below both languages'.
