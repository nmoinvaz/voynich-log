# T772 · Does a line's opener pair with the restart after a stem on the line above?

**No: glance holds (ZL3b).** The restart above gives 92 pairs against 82.5 expected
(O/E 1.12), and 86.6 with the opener class held fixed (O/E 1.06). Both intervals end
under the rival's 1.37, and the gate found that size in 20 of 20 copies.

IT2a beside gives the same verdict (O/E 1.12 and 1.07, gate 19 of 20).

![Seven-pair O/E for line n's opener and restart, by exchange and transcription](t772.svg)

[Every table](t772.md) · [Plan](plan.md)

## Seven-pair totals, Currier A and B

| Reading | Word on line n | Exchange | Units | O | E | O/E | 95% interval | p |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | opener (control) | page | 569 | 118 | 66.6 | 1.77 | 1.57 to 1.97 | .0001 |
| ZL3b | restart | page | 569 | 92 | 82.5 | 1.12 | 0.97 to 1.26 | .062 |
| ZL3b | restart | page x class | 569 | 92 | 86.6 | 1.06 | 0.99 to 1.15 | .053 |
| IT2a | opener (control) | page | 572 | 119 | 67.1 | 1.77 | 1.57 to 1.98 | .0001 |
| IT2a | restart | page | 572 | 92 | 81.8 | 1.12 | 0.97 to 1.28 | .051 |
| IT2a | restart | page x class | 572 | 92 | 86.1 | 1.07 | 0.99 to 1.14 | .037 |

The units are pairs of consecutive lines of one paragraph whose upper line has a drawing
gap. The restart is the first word after the first gap. The lower unit is the next line's
opener. The plan was committed at 9aead653 and the unit count, control and gate at
77e3b908, before any restart total.

## Limits

- A small lean remains. The p values sit near .05, and IT2a passes under one exchange (.037).
- A glance and a memory matched by kind (opener to opener, restart to restart) both fit.
- The control was not blind: T724 published it on the units where both lines are split.
- ZL3b and IT2a read the same pages, so IT2a is not a second sample.

## Checks

- A separate parser gives the same units, observed totals and expectations.
- The fixture passes, and `--mutate=cross`, `lastgap`, `before`, `head`, `unread`,
  `strata` and `cut` each fail it.
- A second run of the gate and the score wrote identical files.

## Reproduction

From the worktree root:

```sh
scripts/t772_run.sh fixture
scripts/t772_run.sh gate
scripts/t772_run.sh score
scripts/t772_run.sh report
uv run --python python3.14 python scripts/t772_graph.py
```
