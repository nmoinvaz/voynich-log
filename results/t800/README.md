# T800: are B paragraph ends padded with words copied from the line above?

**Undecided by the rule.** B fires in ZL and IT2a (p = .0002 in both), A does not (p = .37 and .061). B's hit should not be read as padding: about half of it goes when last lines are compared with other lines of the same word count (exploratory).

Plan and gate: `plan.md`, commit 31e7d7cb. Full tables: `t800.md`.

![A, B and the same-word-count contrast](t800.svg)

## Filed statistics

| Text | A (points) | A p | B (points) | B p |
|---|---:|---:|---:|---:|
| ZL3b | +0.3 | .37 | +7.5 | .0002 |
| IT2a | +1.5 | .061 | +7.4 | .0002 |
| Timm (beside) | +1.7 | .19 | -2.8 | .79 |

A is the whole last line against its paragraph. B is second half minus first half, last lines against all other lines.

The planted end copies gave B +6.7 and A +2.5 on ZL (+7.0 and +2.6 on IT2a). The observed B is that large, but A is not. ZL's 95% interval for A stops at +2.3.

## After the score (exploratory, `t800_after.py`)

B second half minus first, in points (standard error):

| Lines | ZL3b | IT2a |
|---|---:|---:|
| last lines, 4-7 words | +9.0 (2.3) | +8.0 (2.3) |
| other lines, 4-7 words | +4.9 (2.1) | +3.0 (2.0) |
| other lines, 10 words or more | -0.2 (1.0) | -0.7 (1.0) |
| last against other, same word count | +3.2 (2.8) | +3.7 (2.7) |

- Short lines that do not end a paragraph show part of the same tilt. Last lines are mostly short and the other lines mostly long, so B mixes length with position in the paragraph.
- The tilt on short non-last lines comes from the fit. Before the fit it is +0.7 and -0.6. The fit expects a short line's end to copy less than its start, from what it learned on all non-last lines, and short lines do not drop that far.
- With the same word count, the excess left on last lines is within two standard errors of 0.

## Why the gate did not catch it

The gate drew outcomes from chance rates. Those carry no real position profile, so a fitted model that is wrong for short lines could not fail there. A placebo on real outcomes would have shown it: mark some non-last lines as last, matched on word count to the real ones or just short, and require B to stay quiet.

## Limits

- Filler spread over the whole last line, or made of fresh words, is outside the test.
- The same-word-count check was chosen after seeing the score. It does not change the verdict.
- With nothing copied, B called 6.5% to 7.5% of gate runs at a nominal 5%.

## Run

```
scripts/t800_run.sh fixture
scripts/t800_run.sh gate
scripts/t800_run.sh score
scripts/t800_run.sh report
scripts/t800_run.sh after
uv run -q --python python3.14 python -I -B scripts/t800_graph.py
```

All exit 0. A second run of gate, score and after gave byte-identical JSON.
