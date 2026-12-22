# T777 · Are word endings chosen with the next word in view?

**Untestable (exploratory).** On paragraph first lines the two models' predicted ending
shares differ by 0.21 points at most. Planted copies were told apart at most 1 time in 20,
and 16 were needed. No first-line pair's ending was counted.

First lines do change which glyphs the second word starts with: `ch` falls by 7 points in
A and in B. That reaches the word before's ending only weakly.

![s on 20 planted copies under each model](t777.svg)

[Every table](t777.md) · [Plan](plan.md)

## Gate

`s` is 0 if the ending is fixed before the next word is chosen, and 1 if it is chosen with
the next word in view.

| Reading | Body seen | Pairs | SE of s | Best reachable SE | Told apart, of 20 |
|---|---:|---:|---:|---:|---|
| ZL3b | 1+ | 4,048 | 2.56 | 0.73-0.83 | 1 and 0 |
| ZL3b | 5+ | 3,229 | 1.98 | 0.71-0.78 | 1 and 0 |
| IT2a | 1+ | 4,203 | 2.16 | 0.61-0.68 | 0 and 0 |
| IT2a | 5+ | 3,337 | 1.59 | 0.58-0.64 | 0 and 0 |

A better statistic would not rescue it. The gate needs a standard error of about 0.29. The
best any statistic could reach on these pairs is 0.58 to 0.83, so it would take 4 to 8 times
as many first-line pairs.

## The filed rule was biased

As filed, the forward model left out the next word's first glyph. That glyph predicts the
ending whichever way the link runs, so forward only would have read 0.54 to 0.82 instead
of 0. The rule was amended before any first-line ending was read. The gate was planned on the
amended models.

## Limits

- Pairs whose body never appears on later lines are not used (1,697 on ZL3b).
- The first-line tilt on next words is one weight per glyph, fitted on the first lines and
  held fixed in the bootstrap.
- The best reachable SE takes both models' tables as exact.
- ZL3b and IT2a read the same pages, so IT2a is not a second sample.

## Checks

- `t777_premise.py`, written first and apart from the gate script, gives the same units and
  standard errors.
- The fixture plants a large shift, and the same gate passes it.
- A second run of the gate wrote the same numbers.

## Reproduction

From the worktree root:

```sh
scripts/t777_run.sh fixture
scripts/t777_run.sh gate
scripts/t777_run.sh report
uv run --python python3.14 python scripts/t777_graph.py
```
