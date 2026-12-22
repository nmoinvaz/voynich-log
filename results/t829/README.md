# T829: is B's length tie more than the junction?

**Supported.** With the glyphs at every junction held, touching words in B still lean to the same length
(D +.043 in ZL and IT2a, p .001). That is less than half the tie without the hold, and holding one glyph
more on the left word takes it under the rule's bar.

![Tie as more glyphs are held](t829.svg)

## Result

Correlation D of word length between touching words, with p in parentheses.

| Text | First glyph held (T806) | Last glyph held too (rule) | Two last glyphs held | Certain spaces only | Call |
|---|---:|---:|---:|---:|---|
| B, ZL | +.097 (.001) | +.043 (.001) | +.019 (.001) | +.034 (.001) | supported |
| B, IT2a | +.093 (.001) | +.043 (.001) | +.024 (.002) | +.043 (.001) | supported |
| A, ZL | +.066 (.001) | +.033 (.009) | +.025 (.011) | +.018 (.11) | beside |
| A, IT2a | +.075 (.004) | +.032 (.020) | +.032 (.001) | +.032 (.020) | beside |

The last two holds keep the last glyph rule's hold too. IT2a marks no doubtful space, so its certain
column repeats the rule's. The first column equals F901's D exactly (code check).

Held over free is .44 (ZL) and .46 (IT2a) in B.

## Gate and placebo (committed before the score)

200 runs per arm per file. "Supported" counts are for the held test.

| Arm | ZL supported | IT2a supported | Held D, ZL / IT2a | Bar |
|---|---:|---:|---|---|
| tie spread through the word | 200 | 200 | +.073 / +.077 | >= 160 |
| junction only (free test calls 200 and 200) | 0 | 0 | +.001 / -.000 | <= 20 |
| nothing | 0 | 0 | +.001 / -.000 | <= 20 |
| drift | 0 | 0 | +.008 / +.007 | <= 20 |
| per-line level | 0 | 0 | -.001 / -.001 | <= 20 |
| shortening along the line | 0 | 0 | -.001 / -.000 | <= 20 |

Placebo, real words two lines apart: D +.005 (p .32) in ZL and +.003 (p .39) in IT2a. 86% of words can
move under the rule's hold.

## Added after the score

The two-glyph row needed a reference, because holding more glyphs also leaves fewer words free to move.
The gate's tie spread through the word was run again with two last glyphs held (200 runs).

| | ZL free | ZL one | ZL two | IT2a free | IT2a one | IT2a two |
|---|---:|---:|---:|---:|---:|---:|
| Planted spread tie | +.096 | +.073 | +.046 | +.098 | +.077 | +.051 |
| Real B | +.097 | +.043 | +.019 | +.093 | +.043 | +.024 |

The real tie loses much more than a spread tie does at each step. Read as a mix of the two kinds, which
is an assumption and not a test, the last glyph accounts for about 40% of the tie, and the last two
glyphs for more than half.

## Read it with these

- **The verdict is for the one-glyph junction, as filed.** Under two glyphs the rest (+.019, +.024) is
  still above chance but below the bar. Part of it follows the second glyph from the end.
- **A longer hold was not tried.** Three glyphs would leave too few words free to move.
- **With certain spaces only, ZL is at +.034,** just under the bar. F907 found that doubtful spaces
  carry part of the tie.
- **A slow drift leaks a little** (+.008). Real words two and three apart show no tie under the same hold
  (E2 +.002 and E3 -.003 in ZL), so drift is unlikely to make the rest.
- IT2a is another reading of the same pages, not an independent sample.

## Files

| File | What it is |
|---|---|
| plan.md | rule and fills, committed before the gate |
| fixture.json, gate.json, placebo.json, score.json | outputs, each rerun byte-identical |
| after.json | the two-glyph plant, added after the score, rerun byte-identical |
| t829.svg | the graph |

Run `scripts/t829_run.sh fixture|gate|placebo|score|after`, then `scripts/t829_graph.py`. The gate takes
about 12 minutes on three workers.
