# T842: do B's once-only words come in clumps on a line?

**Refuted.** Two once-only words share a line little more often than the shuffles allow: R is +2.8% in ZL
and +1.1% in IT2a, both under the rule's +3% floor. ZL is close to it, three pairs short.

![Once-only pairs over their shuffle mean, on a line and at other distances](t842.svg)

## Result

Pairs of once-only words on one line, at least 2 places apart and more than one glyph edit apart.

| Reading | X | Shuffle mean | R | p | Unsplit words: X, mean, R, p |
|---|---:|---:|---:|---:|---|
| ZL | 1,667 | 1,621.1 | +2.8% | .030 | 551, 530.2, +3.9%, .087 |
| IT2a | 1,594 | 1,577.1 | +1.1% | .250 | 656, 624.2, +5.1%, .026 |

A second count from the words alone gives the same X, Xu and one-edit pairs.

At +3% ZL would need 1,670 pairs. The mean of 999 shuffles is good to about 1 pair, so another draw would
not move the call.

## Beside, no verdict

| Pairs | ZL R | ZL p | IT2a R | IT2a p |
|---|---:|---:|---:|---:|
| touching words | +4.9% | .108 | +10.8% | .006 |
| next line | +0.5% | .351 | +1.5% | .111 |
| 4 or more lines apart | -0.3% | .996 | -0.3% | .995 |
| lines without ZL doubt marks (1,165 lines) | +0.9% | .356 | | |
| Currier A, same line | -2.2% | .942 | -0.9% | .712 |

One-edit pairs on a line are 5 in each reading against 3.6 shuffled (p .28 and .27).

## Gate and placebo (committed before the score)

| Arm | Bar | ZL supported | IT2a supported | ZL mean R | IT2a mean R |
|---|---|---:|---:|---:|---:|
| 6% of once-only words moved beside another | at least 18 of 20 | 19 | 20 | +10.1% | +9.8% |
| nothing planted | at most 2 of 200 | 0 | 0 | -0.0% | +0.1% |
| nothing planted, p <= .005 | at most 5 of 200 | 1 | 0 | | |
| length lean only | 0 of 20 | 0 | 0 | +0.2% | -0.0% |

The length arm put .58 and .57 of length variance between lines, against .16 and .17 shuffled. The gate is
byte-identical with and without `python -I`.

Placebo, a line against the same-numbered line of the next B page: R +1.1% (p .22) in ZL and +1.3%
(p .21) in IT2a. In T835, without the page third, it was +4.2% and +3.0% on the same pair counts. That
lean was mostly the line's place on the page.

## Read it with these

- **Refuted means below the floor, not zero.** ZL's +2.8% has p .030. A lean of a few percent is not
  ruled out.
- **The floor decided it.** The other refuting condition, p > .05 in both, is not met.
- **Touching words lean more in IT2a** (+10.8%, p .006) than in ZL (+4.9%, p .11). It is one row of
  several, was filed as beside, and the rule skips touching pairs.
- IT2a is another reading of the same pages, not an independent sample.

## Files

| File | What it is |
|---|---|
| plan.md | rule, fills and each gate bar's chance rate, committed before the gate |
| power.json | how often a planted copy is supported, run before the gate |
| fixture.json, gate.json, placebo.json, score.json | outputs, each rerun byte-identical |
| t842.svg | the graph |

Run `scripts/t842_run.sh fixture|power|gate|placebo|score`, then `scripts/t842_graph.py`. The gate takes
about 3 minutes on three workers.
