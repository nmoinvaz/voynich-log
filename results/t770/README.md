# T770 · Does a line's opener pair with the second word of the line above?

**No: glance holds (ZL3b).** The second word above gives 117 pairs against 137.9
expected (O/E 0.85), and 129.8 with the opener class held fixed (O/E 0.90). Both
intervals end under the rival's 1.31, and the gate found that size in 20 of 20 copies.

IT2a beside gives the same verdict (O/E 0.83 and 0.90, gate 16 of 20).

![Seven-pair O/E for the first three words of the line above, by exchange and transcription](t770.svg)

[Every table](t770.md) · [Plan](plan.md)

## Seven-pair totals, Currier A and B

| Reading | Word above | Exchange | Units | O | E | O/E | 95% interval | p |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | first (control) | page | 2027 | 632 | 393.2 | 1.61 | 1.53 to 1.68 | .0001 |
| ZL3b | second | page | 2027 | 117 | 137.9 | 0.85 | 0.72 to 0.98 | .99 |
| ZL3b | second | page x class | 2027 | 117 | 129.8 | 0.90 | 0.79 to 1.01 | .97 |
| ZL3b | third | page | 2021 | 156 | 158.8 | 0.98 | 0.86 to 1.11 | .63 |
| ZL3b | third | page x class | 2021 | 156 | 148.4 | 1.05 | 0.95 to 1.16 | .16 |
| IT2a | first (control) | page | 1998 | 627 | 389.8 | 1.61 | 1.53 to 1.69 | .0001 |
| IT2a | second | page | 1998 | 115 | 137.9 | 0.83 | 0.71 to 0.96 | .99 |
| IT2a | second | page x class | 1998 | 115 | 127.8 | 0.90 | 0.79 to 1.01 | .98 |
| IT2a | third | page | 1992 | 159 | 160.0 | 0.99 | 0.88 to 1.12 | .56 |
| IT2a | third | page x class | 1992 | 159 | 152.6 | 1.04 | 0.95 to 1.14 | .20 |

The units are pairs of continuing lines inside a paragraph, with the upper line never
the head line and its first word opening on y, o, d, s or q. The lower unit is the next
line's opener. The plan was committed at 84bf04e9 and the unit count, control and gate
at fc278486, before any second-word total.

## Amendment

The issue first required the control under both exchanges. The page x class exchange
keeps every (upper class, lower opener) pair, so its control p is 1 by construction.
The rule was amended at eace62dc, before any score: the control is judged on the page
exchange.

## Limits

- Lines whose opener above starts no pair were not scored.
- ZL3b and IT2a read the same pages, so IT2a is not a second sample.
- The gate shows power at 1.31 only. A weaker tie is judged by the intervals alone, which top out at 1.01.

## Checks

- A separate parser gives the same units, O and E for all 18 cells.
- The fixture passes, and `--mutate=head`, `cross`, `opener`, `skip`, `strata` and `cut`
  each fail it.
- A second run of every step changed no file.

## Reproduction

From the worktree root:

```sh
scripts/t770_run.sh fixture
scripts/t770_run.sh gate
scripts/t770_run.sh score
scripts/t770_run.sh report
uv run --python python3.14 python scripts/t770_graph.py
```
