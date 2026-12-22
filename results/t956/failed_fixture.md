# First T956 fixture run

At 9ef75e9f the deliberate late mutation failed as intended at
`whole-locus assignment`. The ordinary gate then stopped in fixtures
before opening any transcription.

```text
    require(verdict([head, carry, head]) == "undecided", "uncertain")
ValueError: uncertain
```

The synthetic carry fixture supplied these paragraphs.

| Page | P records | Hand states | Classification |
|---|---|---|---|
| f1r | 1 | 3 | 3 |
| f1r | 3 through 9 | 4 @ @ ? ? ? 5 | mixed |
| f1v | 1 | @ | unknown |

The two known hands in the middle paragraph take precedence over
unknowns. The coordinator approved correcting that expected verdict
to refuted and checking the prefix through record 8 as undecided.
All fixture records, production logic and thresholds stay unchanged.
