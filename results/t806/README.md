# T806: do touching words in B lean to the same length?

Yes, by the filed rule with three approved amendments: **supported**. Touching words lean to the same length in both files (D +.097 and +.093, p .001), and words two or three apart do not. The long-pair check did not pass, so split words are not ruled out.

![Correlation of word length by distance](t806.svg)

## Score

Correlation of length residuals, with p in parentheses. A is beside and not in the verdict.

| | Pairs 1 apart | E1 | E2 | E3 | D | L |
|---|---:|---:|---:|---:|---:|---:|
| B, ZL | 12,815 | +.095 (.001) | +.009 (.18) | -.012 | +.097 (.001) | -.017 (.85) |
| B, IT2a | 12,540 | +.096 (.001) | +.008 (.19) | -.004 | +.093 (.001) | +.019 (.13) |
| A, ZL | 4,261 | +.078 (.001) | +.001 (.49) | +.023 | +.066 (.001) | +.038 (.08) |
| A, IT2a | 3,997 | +.058 (.001) | -.025 (.93) | -.009 | +.075 (.004) | +.008 (.38) |

## Gate and placebo (committed before the score)

Calls out of 200 runs on exchanged words.

| Arm | ZL | IT2a | Bar |
|---|---:|---:|---|
| match .035, D | 183 | 183 | >= 160 |
| match .07, L | 188 | 177 | >= 150 |
| nothing, D | 5 | 10 | <= 20 |
| drift over 10 words, D | 1 | 0 | <= 20 |
| per-line preference, D | 0 | 0 | <= 20 |
| shortening along the line, D | 9 | 10 | <= 20 |
| 6% of words split, L | 9 | 5 | <= 20 |

Pairs that never touch gave D p .52 and .55 and E1 p .12 and .09, so the question is testable.

## Read it with these

- **Split words make the same shape.** 6% of words cut in two gives E1 +.064 (ZL) and +.075 (IT2a), and passes D in all 200 runs. ZL marks 1,634 doubtful spaces in B (8.0% of separators), read here as spaces. IT2a has no such mark and shows the same tie.
- **L's zero sits below zero on real text.** On pairs that never touch it is -.024 (ZL) and -.050 (IT2a). The shortening arm reads -.036 and -.024. Picking long words interacts with position effects, so L is harder to pass than the gate shows. Seen after the fact; the verdict is unchanged.
- **The placebo is not exactly zero.** E1 is +.011 and +.012 on pairs that never touch. IT2a's E2 there has p .02, one of six such values and not in the rule.

## Files

| File | What |
|---|---|
| plan.md | rule fills, amendments and their pilot numbers |
| fixture.json, gate.json, placebo.json, score.json | outputs |
| ../../scripts/t806_tie.py, t806_run.sh, t806_graph.py | `t806_run.sh fixture\|gate\|placebo\|score [OUTDIR]` |
