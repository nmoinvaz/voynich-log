# T823: does the length tie reset at the line break?

**Untestable.** In ZL B the penultimate and last word of a line show no length tie (W +.011, p .34), so there is nothing to watch reset. The hypothesis is neither supported nor refuted. The planted tie in the gate was .07, and T806 never measured this pair, since it left out each line's last word.

![Length correlation by where the two words stand](t823.svg)

## Results

r is the correlation of length residuals against exchanged words. The first row is the verdict; the rest are beside.

| Reading and test | Line pairs or gaps | W | p (W) | X | p (X) | Call |
|---|---:|---:|---:|---:|---:|---|
| **ZL, line break** | 1,693 | +.011 | .34 | -.008 | .64 | untestable |
| IT2a, line break | 1,947 | +.045 | .024 | +.019 | .18 | undecided |
| ZL, opener | 1,767 | +.125 | .001 | +.007 | .40 | resets |
| IT2a, opener | 1,938 | +.178 | .001 | +.019 | .20 | resets |
| ZL, drawing gap | 179 | -.044 | .72 | +.091 | .072 | untestable |
| IT2a, drawing gap | 193 | +.001 | .50 | +.028 | .34 | untestable |
| ZL, line break, first glyph removed | 1,693 | -.040 | .94 | +.012 | .32 | untestable |
| IT2a, line break, first glyph removed | 1,947 | -.020 | .82 | +.019 | .21 | untestable |

## Gate (committed before the score)

200 runs each on exchanged words, ZL B, tie .07.

| Arm | W | X | Resets | Carries | No verdict | Bar |
|---|---:|---:|---:|---:|---:|---|
| tie across breaks | +.067 | +.067 | 13 | 134 | 53 | carries >= 120, resets <= 20 |
| tie that resets | +.071 | +.002 | 146 | 4 | 50 | resets >= 120, carries <= 20 |
| nothing planted | +.002 | -.001 | 12 | 1 | 187 | W called <= 20: it was 18 |

## After the score

Run as a check on the code, since W was so far under the planted tie. It is not part of the rule.

| Pair of neighboring words | ZL r | IT2a r |
|---|---:|---:|
| mid-line, third word to penultimate | +.085 | +.106 |
| the pair before the last one | +.090 | +.120 |
| penultimate and last, all lines | +.024 | +.047 |

The code gets the known tie back mid-line, at about T806's level. The drop is at the last word.

## Read it with these

- **Power is about 70%** (500 runs: carries 67%, resets 74%). No verdict was a likely outcome even with a real effect. The bars were filed at 160 right calls, and lowered to 120 after a trial on exchanged words, before any real score.
- **A .07 tie would seldom read this low.** ZL's +.011 is about 2.4 standard errors under .07, taking the standard error as about .024 on 1,693 pairs.
- **The opener rows read "resets" in both readings.** They are beside and carry no verdict. They do not rescue the filed test.
- **The room left is a likely cause, not a tested one.** The last word is sized to it (F495), which would loosen its tie to the word before.
- **No placebo on real text in this gate.** The mid-line rows above are a positive control, seen after the score.

## Files

| File | What |
|---|---|
| plan.md | amended rule, fills and unit counts |
| counts.json, fixture.json, gate.json, score.json | unit counts, fixture, gate and score, each rerun byte-identical |
| where.json | the check after the score |
| ../../scripts/t823_reset.py, t823_run.sh | `t823_run.sh count\|fixture\|gate\|score [OUTDIR]` |
| ../../scripts/t823_where.py, t823_graph.py | check after the score, graph |
