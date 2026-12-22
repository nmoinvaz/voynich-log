# T842 plan

Committed before the gate, the placebo and the score. The rule is the filed one (issue #445, tasks.csv),
with Random(f'842:{label}'). No once-only pair has been counted on a line of the text as written.

It is T835's test with three changes: the cells add the line's third of the page, the unplanted arm lets
2 of 200 copies be supported, and the seeds are new.

## Inputs

| Text | File | sha256 |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

## Rule

X = pairs of once-only words on one line, at least 2 places apart and more than one glyph edit apart.
Words are exchanged within page, third of the page, paragraph-first line, last line, first, middle or
last slot and length (2 or less, 3, ..., 7, 8 or more). R = X over the mean of 999 shuffles, minus 1.
p is one-sided. Ru is R over pairs of two once-only words that do not split cleanly into two words each
used 5 or more times.

| Verdict | Condition |
|---|---|
| supported | p <= .005, R >= +5% and Ru > 0, in both ZL and IT2a |
| refuted | p > .05 in both, or R < +3% in both |
| undecided | otherwise, or the placebo gives p <= .005 in either reading |

## Gate, per reading, on shuffled copies only

| Arm | Plant | Runs | Bar | A sound test fails it |
|---|---|---:|---|---|
| clumps | 6% of once-only words moved beside another on a line, cell counts kept | 20 | supported >= 18 | under 1 in 1,000 |
| nothing | none | 200 | supported at most 2, p <= .005 at most 5 | about 1% per reading |
| length | words exchanged so each line leans to one length, rarity ignored | 20 | supported 0 | about 4% to 5% per reading |

The last column is chance. For the clump arm, 200 runs of their own (`power.json`) were all supported in
both readings. The other two use T835's rate of 2.0 to 2.5 supported shuffles in 1,000.

Placebo: the same count between a line and the same-numbered line of the next page.

## Fills the filed rule leaves open

1. Once-only is counted over every paragraph locus of the reading, all pages and languages. Glyph units
   are T806's, and [a:b] takes a. A word with an unreadable glyph counts as a type and takes no slot.
2. Slot and distance go by place in the written line, so a left-out word keeps its place.
3. A page's line n of N (from 0, all its paragraph lines) is in third 3n // N.
4. "Words used 5 or more times" comes from the same count as once-only (T252's split test). "R > 0" for
   unsplit words must hold in both readings.
5. A gate run is supported when that one reading meets p, R and Ru.
6. A moved word swaps places with a word of its cell from another line.
7. Length arm: within page, third, paragraph line and slot, words sorted by length go to slots sorted by
   2 x line draw + slot draw.
8. Next page means the next B page in file order, and lines are numbered within their page.
9. "Lines without ZL doubt marks" is run on ZL only: lines with no [, ? or , in their text.
10. Readings are taken in sorted order (IT, ZL).

## Fixture

T835's: the hand-made page gives X 4, Xu 3 and one-edit pairs 2, also by a second brute-force count, and
its five lines fall in thirds 0, 0, 1, 1, 2. Made-up texts: clumps are supported, no plant and
adjacent-only pairs are refuted, and clumps of split words alone are undecided. Shuffles keep their cells.

## Order

1. Commit this plan, the script, the fixture and the power runs.
2. Run the gate with and without python -I, check the two are byte-identical, and commit it.
3. Run the placebo and commit it.
4. Score only if the gate passes.
