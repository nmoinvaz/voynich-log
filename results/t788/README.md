# T788 · Does a word keep its d form in Claston's alphabet?

**Refuted.** In Claston's v101 reading, a word that leans toward the `7` and `6` forms in one half of the book does not do so in the other. S = -7.5 against a shuffle mean of 0.0 and SD of 10.3, one-sided p = .774.

The claim is about v101's forms only. It says nothing about whether EVA counts are right.

![Each word type's lean in the two halves](t788.svg)

[Every table](t788.md) · [Plan](plan.md)

## Result

| Measure | Value |
|---|---:|
| d tokens compared | 8,077 |
| word types with 3+ tokens in each half | 117 |
| word types with variation in both halves | 107 |
| S | -7.5 |
| S at the shuffle's 95% point | 17.1 |
| correlation of z across halves | -.065 |

## Gate

Passed on stand-in labels, and committed before the real score. 200 runs per arm.

| Plant | SD (logit) | Bar | Called |
|---|---:|---|---:|
| word preference | .5 | >= 160 | 200 |
| none | 0 | <= 20 | 10 |
| local copying, page x word | 1 | <= 20 | 20 |
| line drift | 1 | <= 20 | 3 |

Local copying sits at its bar. Under that much copying the test calls about 10% of the time, not 5%. This does not weaken a refutation.

## Departure from the filed rule

The filed rule does not say that units are one `d` token per word type, line, previous glyph and next glyph. The proposal did, and the filed counts assume it.

## Limits

- A preference of SD .5 logit or larger was always detected. That is a share of about .15 to .32 at one SD either side. Smaller ones can be missed: a check before filing found SD .25 in 120 of 200 runs.
- Only v101 records the forms, so there is no second transcription.
- Forms `7` and `6` are pooled.
- A form tied to something other than the word, such as the page or the neighboring glyphs, is held fixed here and not tested.
- The ten largest terms in [the tables](t788.md) were picked after the score.

## Reproduction

From the worktree root:

```sh
scripts/t788_run.sh fixture
scripts/t788_run.sh gate
scripts/t788_run.sh score
scripts/t788_run.sh report
uv run --python python3.14 python scripts/t788_graph.py
```

A second run of `gate` and of `score` wrote the same files.
