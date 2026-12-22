# T774 · Does the opener tie jump a gallows head to the paragraph before?

**No: glance holds (ZL3b).** The previous paragraph's last opener above line 2's opener
gives 56 of the seven pairs against 56.4 expected (O/E 0.99, interval 0.86 to 1.12). The
rival memory predicted 1.37, and the gate found that size in 20 of 20 copies.

IT2a beside gives the same verdict (O/E 1.02, gate 19 of 20).

![Seven-pair O/E on continuing lines and across a gallows head, by transcription](t774.svg)

[Every table](t774.md) · [Plan](plan.md)

## Seven-pair totals, Currier A and B

| Reading | Units compared | Units | O | E | O/E | 95% interval | p |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | continuing lines (control) | 2119 | 504 | 310.1 | 1.63 | 1.53 to 1.72 | .0001 |
| ZL3b | across the head | 442 | 56 | 56.4 | 0.99 | 0.86 to 1.12 | .59 |
| IT2a | continuing lines (control) | 2058 | 491 | 301.8 | 1.63 | 1.53 to 1.72 | .0001 |
| IT2a | across the head | 434 | 57 | 56.0 | 1.02 | 0.89 to 1.14 | .45 |

The unit is a paragraph break on one page whose new paragraph opens on a gallows. The upper
word is the opener of the previous paragraph's last line, the lower word the opener of the
new paragraph's line 2. The plan was committed at 84aada6d and the unit count, control and
gate at 4b30c140, before any observed total.

## Limits

- A glance and a memory that is reset at each paragraph both predict this miss.
- Line 2 rarely opens on `q`, so the result rests mostly on y>o and y>d.
- ZL3b and IT2a read the same pages, so IT2a is not a second sample.

## Checks

- A separate parser gives the same units, observed totals and expectations.
- The fixture passes, and `--mutate=cross`, `head`, `mark`, `short`, `first`, `control`,
  `strata` and `cut` each fail it.
- A second run of the gate and the score wrote identical files.

## Reproduction

From the worktree root:

```sh
scripts/t774_run.sh fixture
scripts/t774_run.sh gate
scripts/t774_run.sh score
scripts/t774_run.sh report
uv run --python python3.14 python scripts/t774_graph.py
```
