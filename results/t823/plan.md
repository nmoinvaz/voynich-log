# T823 plan

Committed before any real-text score. Seed Random(823).

The gate ran once before this commit, by a shell slip after a fixture check failed. It reads exchanged words only. It was rerun after the commit.

## Inputs

| Text | File | sha256 |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

## Rule, as amended

The filed rule (issue #426) stands, with new gate bars. The coordinator approved them before this commit.

A call needs W's p <= .05. It is **resets** if X <= W/3 and X's p > .05, **carries** if X >= 2W/3 and X's p <= .05, and undecided otherwise. If W's p is over .05 the text is untestable.

| Gate arm (200 runs, exchanged words, ZL B, tie .07) | Bar |
|---|---|
| tie along the running word order, across breaks | carries >= 120, resets <= 20 |
| tie that resets at each line break | resets >= 120, carries <= 20 |
| nothing planted | W called in <= 20 |

The bars were filed at 160 right calls. A trial on exchanged words gave 134 carries and 146 resets, with 13 and 4 opposite calls. The bars were lowered after that trial. The gate uses the trial's seeds, so it will repeat those numbers.

**Power is about 70%** (500 runs: carries 67%, resets 74%). No verdict is a likely outcome even with a real effect.

## Fills

1. Line pairs are consecutive paragraph-text lines on a page, the upper without `<$>` and the lower without `<%>`.
2. The upper line has at least 3 words and the lower at least 2. The space between the penultimate and last word is certain and has no drawing gap. All three words are readable.
3. Positions are first, last, penultimate, else the count from the start. A residual is length less page mean, less position mean, over all readable words.
4. Words are exchanged within page and position. The first glyph is not held.
5. W and X are (mean product - null mean) / sqrt(variance x variance), on 999 exchanges. p values are one-sided.
6. Beside, no verdict. Opener: W is the opener and second word of the lower line, X the upper line's last word and the opener. Drawing gap (`<->` only): W is the two words before the gap, X the words on either side.
7. Beside, no verdict: the line-break test after taking each first glyph's mean length off its words. T806 held the first glyph and this null does not, so the junction could put tie into W alone.

IT2a is scored beside, on every reading above.

## Units

| Reading | Line break | Opener | Drawing gap |
|---|---:|---:|---:|
| ZL | 1,693 | 1,767 | 179 (27 pages) |
| IT2a | 1,947 | 1,938 | 193 (26 pages) |
