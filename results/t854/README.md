# T854: do e runs carry over from a word to the words just after it?

**Supported by the fixed rule, narrowly in IT2a.** Runs 2 to 8 words apart agree in length more often than
their word frames and page predict: r is .020 in ZL and .015 in IT2a. IT2a sits on the .015 floor, and
half of 20 other shuffle seeds put it just under.

![r for pairs of e runs at each distance](t854.svg)

## Result

Each e run is marked one e against two or more, less what its word frame predicts. A pair is two runs on
one page, 2 to 8 words apart, in words 3 or more glyph edits apart.

| Reading | Pairs | r | p | Placebo r | Placebo p |
|---|---:|---:|---:|---:|---:|
| ZL | 30,814 | +.0203 | .001 | -.0048 | .813 |
| IT2a | 31,257 | +.0153 | .003 | -.0080 | .919 |

The placebo takes the earlier word from the next page, at the same word place. A second count from the
words alone gives the same pairs and mean product.

## How close IT2a is

Added after the score, no verdict: the same rule under 20 other shuffle seeds (`stability.json`).

| Reading | r >= .015 | p <= .005 | Mean r | r range |
|---|---:|---:|---:|---|
| ZL | 20 of 20 | 20 of 20 | .0206 | .0200 to .0209 |
| IT2a | 10 of 20 | 19 of 20 | .0150 | .0147 to .0152 |

The filed seed gave IT2a .0153, at the top of that range. Against all 20 seeds' shuffles together its r is
.01502. The verdict stands by the rule, but IT2a's side of it is a coin flip on the floor. That the tie is
above zero does not depend on the seed.

## Beside, no verdict

| Pairs | ZL r | ZL p | IT2a r | IT2a p |
|---|---:|---:|---:|---:|
| next word | +.0331 | .007 | +.0342 | .010 |
| 9 to 16 words on | +.0057 | .123 | +.0059 | .116 |
| 17 to 40 words on | +.0037 | .103 | +.0024 | .190 |
| 2 to 8, same paragraph | +.0234 | .001 | +.0163 | .001 |
| 2 to 8, other paragraph | -.0064 | .614 | +.0047 | .403 |
| 2 to 8, Currier A | -.0072 | .722 | -.0066 | .696 |
| 2 to 8, Currier B | +.0246 | .001 | +.0181 | .002 |
| i runs, 2 to 8 | +.0168 | .080 | +.0178 | .070 |

## Gate (committed before the placebo and the score)

Every copy starts with the marks exchanged within frame over the book.

| Arm | Bar | ZL supported | IT2a supported | ZL mean r | IT2a mean r |
|---|---|---:|---:|---:|---:|
| nothing planted | at most 2 of 200 | 0 | 0 | +.0001 | +.0000 |
| one level per page | at most 2 of 200 | 0 | 0 | -.0009 | -.0010 |
| a run copies an earlier one, chance .15 | at least 18 of 20 | 20 | 20 | +.0323 | +.0302 |

The gate is byte-identical with and without `python -I`.

## Read it with these

- **The tie is small.** A plant that copies with chance .15 gives r .030, well above either reading.
- **It fades with distance.** It is largest at the next word and under .006 past 8 words.
- **It is shown in B only.** A has a fifth of B's pairs, so its r is loose.
- **The paragraph split settles little.** Pairs across a paragraph break are few, about 3,000.
- **It does not say why.** A paragraph habit or a drift down the page also counts as carrying over.
- IT2a is another reading of the same pages, not an independent sample.

## One fix after the gate

The first score run crashed in the paragraph split, after it had printed IT2a's main row. The fix touches
only that split and adds a fixture check for it. The main path is unchanged, and the gate and placebo
reran byte-identical.

## Files

| File | What it is |
|---|---|
| plan.md | rule, fills and each gate bar's chance rate, committed before the gate |
| power.json | how often a planted copy is supported, run before the gate |
| fixture.json, gate.json, placebo.json, score.json | outputs, each rerun byte-identical |
| stability.json | the 20 other seeds |
| t854.svg | the graph |

Run `scripts/t854_run.sh fixture|power|gate|placebo|score`, then `scripts/t854_graph.py`.
`scripts/t854_stability.py` takes the transcription folder and `results/t854`.
