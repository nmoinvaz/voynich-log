# T767 · Does a paragraph's second line pair with the text after the gallows head?

**Undecided (ZL3b).** Both candidates fail the power gate, so neither gets a call.
Line 1's second word shows an excess (28 pairs against 21.3, p .0097) with 15 of 20
plants found where 16 are needed. The glyph after the head's gallows shows none
(28 against 29.3).

IT2a beside: the second word passes its gate at 16 of 20 and meets the carry
conditions (25 against 19.4, p .022).

![Seven-pair O/E for the two upper candidates, by transcription and language](t767.svg)

[Every table](t767.md) · [Plan](plan.md)

## Seven-pair totals, Currier A and B

| Reading | Upper candidate | Paragraphs | O | E | O/E | 95% interval | p | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b | (a) second word | 624 | 28 | 21.3 | 1.31 | 1.07 to 1.57 | .0097 | 15/20, untestable |
| ZL3b | (b) after the gallows | 623 | 28 | 29.3 | 0.96 | 0.81 to 1.10 | .75 | 10/20, untestable |
| IT2a | (a) second word | 623 | 25 | 19.4 | 1.29 | 1.04 to 1.58 | .022 | 16/20, testable |
| IT2a | (b) after the gallows | 623 | 28 | 28.3 | 0.99 | 0.83 to 1.13 | .63 | 13/20, untestable |

The lower unit is line 2's opener. Openers are exchanged among these paragraphs within
page. The plan and gate were committed at 3113641e, before any observed total.

## Limits

- The excess in (a) was not compared with line 1's other words, so it may not belong
  to the word after the head.
- 53 of 194 ZL3b pages hold one such paragraph and cannot be exchanged. They pull O/E
  toward 1.
- ZL3b and IT2a read the same pages, so IT2a is not a second sample.
- Only one paragraph (ZL3b f5v) has a lone gallows head.

## Checks

- A separate parser gives the same four O and E.
- Each simulated exchange mean matches the exact one within four standard errors.
- The fixture passes, and `--mutate=gallows`, `skip`, `strata` and `cut` each fail it.
- A second run of every step changed no file.

## Reproduction

From the worktree root:

```sh
scripts/t767_run.sh fixture
scripts/t767_run.sh gate
scripts/t767_run.sh score
scripts/t767_run.sh report
uv run --python python3.14 python scripts/t767_graph.py
```
