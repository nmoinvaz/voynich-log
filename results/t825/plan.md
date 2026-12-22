# T825 plan: do words directly above each other share the length tie?

Issue #428. Seed Random(825). Committed before the gate.

## Hypothesis

In B, the length tie (F901, F907) is partly a matter of place on the page, not only writing order.
A mid-line word leans to the length of the words directly above it more than to words far along the
line above.

## Rule, as filed

- ZL3b B paragraph lines and the line above in the same paragraph, both without drawing gaps.
- Lower words are mid-line (not first or last). A lower word needs both a near and a far word.
  - near: mid-line words above starting within 2 glyphs of the lower word's start column
  - far: 10 or more away
- Length in glyphs minus the page mean and line-position mean, as T806.
- C = mean(lower x near above) - mean(lower x far above), over the residual variance.
- W = C minus its mean when the line above is exchanged for another line of the same page
  (999 draws, one-sided p).
- supported if W >= .025 and p <= .05. refuted if W < .025 and p > .05. Otherwise undecided.

## Gate, as filed

200 runs each. Words are exchanged within page and position unless stated.

| Arm | Planted | Supported calls |
|---|---|---:|
| column | a column tie of .05 | >= 160 |
| nothing | | <= 20 |
| side | a side-by-side tie only, .097 | <= 20 |
| whole line | a whole-line tie with the line above, .05, no column tie | <= 20 |
| rotated | real lines, each upper line's mid-line words rotated a random nonzero number of places | <= 20 |

Code check: the left-neighbor tie on the same lower words is at least .06 with p <= .05. If it fails,
there is no verdict.

Beside, no verdict: IT2a B; ZL A; first-glyph mean lengths removed; pairs within one edit dropped;
near above against exchanged alone (V).

## Fills

1. Paragraph lines are every P locus type. Centered, right-aligned and title lines are kept, though
   their column does not start at the margin. They hold 32 of 10,237 ZL B lower words.
2. A column is the glyphs before a word on its line plus one for each space. It is a proxy for
   position on the page. An unreadable word takes its written length. Doubtful spaces are spaces.
3. A drawing gap is `<->` or `<~>` anywhere in the line, edges included.
4. Page and position means are over all readable words of the language's paragraph text. Positions
   are first, last and the place counted from the start.
5. The residual variance is over readable mid-line words.
6. Several near or far words count as their mean. C is pooled over lower words.
7. A stand-in line is any gap-free paragraph line of the page other than the lower line and the line
   really above it. Each lower line draws its own, with replacement. A lower word with no near or no
   far word under a draw drops out of that draw.
8. The code check's left neighbor is the word before on the same line, the first word included. Its
   null exchanges words within page and position.
9. Planted sizes are calibrated on exchanged words:
   - column: the mean W of the runs is .05
   - side: the mean left-neighbor tie is .097
   - whole line: the mean excess correlation between a mid-line word and any mid-line word of the
     line above is .05
10. Rotation moves the readable mid-line words among their own places. A moved word takes the mean of
    its new place. Lower lines stay as written. Stand-in lines are rotated too.
11. One edit: an upper word at most one glyph from the lower word is left out of near and far.
12. First glyph removed: the mean length of each first glyph comes off the lengths. Columns stay.

## Units

| Reading | Lower lines | Lower words | Stand-ins per line |
|---|---:|---:|---:|
| ZL B (rule) | 1,799 | 10,237 | 37 |
| IT2a B | 1,790 | 10,099 | 38 |
| ZL A | 849 | 2,970 | 14 |

The sizing before filing gave about 9,000 words. It counted stand-in lines, which hold fewer words
than the lines really above.
