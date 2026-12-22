# T825: do words directly above each other share the length tie?

**Refuted.** In B, a mid-line word's length leans no more to the words directly above it than to words
far along the line above (W -.005, p .68). The same words do lean to the word on their left (+.124), so
the tie runs along the line and does not reach down the page.

![Excess correlation with the line above, by reading and control](t825.svg)

## Result

W is near above minus far above, the rule's quantity. V is near above alone. Both are correlations in
excess of the same words set under other lines of the page.

| Reading | W | p | V | p of V | Lower words | Verdict |
|---|---:|---:|---:|---:|---:|---|
| ZL B | -.005 | .68 | +.008 | .21 | 10,237 | refuted |
| IT2a B | -.001 | .56 | +.015 | .08 | 10,099 | beside |
| ZL A | -.022 | .84 | +.000 | .49 | 2,970 | beside |
| ZL B, first glyph removed | -.000 | .51 | +.011 | .12 | 10,237 | beside |
| ZL B, pairs within one edit dropped | -.009 | .80 | -.000 | .53 | 9,669 | beside |

Code check: the left-neighbor tie on the same lower words is +.124 (p .001, bar .06). It is not F901's
+.097, which used other words and took off the tie two and three words apart.

## Gate

200 runs each, ZL B. Passed, and committed before the score.

| Arm | Planted size | Mean W | Supported | Refuted | Undecided | Bar on supported |
|---|---:|---:|---:|---:|---:|---:|
| column | .055 | +.055 | 197 | 2 | 1 | >= 160 |
| nothing | 0 | -.002 | 0 | 194 | 6 | <= 20 |
| side by side only | .099 | -.000 | 0 | 194 | 6 | <= 20 |
| whole line | .049 | +.000 | 1 | 190 | 9 | <= 20 |
| rotated real lines | none | +.008 | 8 | 175 | 17 | <= 20 |

## Read it with these

- **A column is a glyph count.** Glyphs and spaces differ in width, so it is only a proxy for where a
  word stands on the page. A poor proxy would weaken a real tie.
- **The column plant came out at .055, not the .05 filed.** Calibration on 20 pilot runs overshot.
- **How small a tie is left open.** With the spread found in sizing (.0116), a column tie much above
  .014 is unlikely. This bound is not part of the rule.
- **A cause confined to one line is not ruled out.** Letters that swell or shrink as the hand moves
  along a line would look the same as a tie in writing order.
- **The line above as a whole does not share it either.** V is +.008 (p .21) in ZL B.
- Centered, right-aligned and title lines hold 32 of the 10,237 lower words.

## Files

| File | What it is |
|---|---|
| plan.md | rule, gate and fills, committed before the gate |
| counts.json, fixture.json, gate.json, score.json | unit counts, fixture, gate and score, each rerun byte-identical |
| t825.svg | the graph |

Run `scripts/t825_run.sh count|fixture|gate|score`, then `scripts/t825_graph.py`. The gate takes about
two minutes.
