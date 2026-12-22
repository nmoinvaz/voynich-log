# T781 · Do the quire 20 margin stars classify their paragraphs?

**Refuted (exploratory).** Paragraph text does not depend on whether its star has 7 or 8 points, or has a centre dot, at the effect sizes planted. None of the four tests reaches its bar.

The closest is dotted or not, on words: ZL p .022 against a bar of .0125, and IT2a p .144.

![p of the four tests under both transcriptions](t781.svg)

[Every table](t781.md) · [Plan](plan.md)

## Tests

| Comparison | Set | ZL3b p | IT2a p |
|---|---|---:|---:|
| 7 or 8 points | words | .069 | .072 |
| 7 or 8 points | bigrams | .582 | .689 |
| dotted or not | words | .022 | .144 |
| dotted or not | bigrams | .904 | .867 |

A pass needed ZL p <= .0125 and IT2a p <= .05.

## Gate

Passed on random labels, and committed before any real class was scored.

| Plant in one class | Share of its words | Found by | Points, of 20 | Dot, of 20 |
|---|---:|---|---:|---:|
| 5 words of its own | 5% | word test | 19 | 20 |
| `q` on 40% of `o` words | about 9% | bigram test | 17 | 20 |
| Nothing, word test | 0% | | 0 | 0 |
| Nothing, bigram test | 0% | | 0 | 1 |

## Change to the filed counts

The filed 221 points paragraphs included 7 ambiguous star comments, such as `7/8 points`. My parser had forced them into a class. The coordinator ruled to drop them before anything was scored, leaving 214 (128 seven, 86 eight). The [plan](plan.md) lists them.

## Limits

- A smaller class effect than the planted ones would be missed.
- The star shapes are one transcriber's reading, not checked on the images.
- Dots mostly alternate, so the dot test also says that alternate paragraphs do not differ.
- Dark stars and star tails are not compared.
- IT2a reads the same pages under ZL's star classes, so it is not a second sample. It lacks line f106r.29.

## Reproduction

From the worktree root:

```sh
scripts/t781_run.sh fixture
scripts/t781_run.sh gate
scripts/t781_run.sh score
scripts/t781_run.sh report
uv run --python python3.14 python scripts/t781_graph.py
```

A second run of `gate` and of `score` wrote the same files.
