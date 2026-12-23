# T1408: recount of T135's odd-even word contrast

**Verdict: supported.** All deciding values match under the reviewed code's convention with the
loader as it ran when T135 was logged (letters inside {...} deleted). The call follows: parity
is below the pair-block split in A and B, and the rule for alternation is not met.

## Values

Own split seed 1408, 200 splits. Seed 4 is the code's seed.

| Value | T135 | Recount, seed 1408 | Recount, seed 4 |
|---|---:|---:|---:|
| A lines | 897 | 897 | 897 |
| B lines | 2,061 | 2,061 | 2,061 |
| A parity ratio | 1.07 | 1.09 | 1.07 |
| B parity ratio | 1.46 | 1.48 | 1.46 |
| A block ratio | 1.70 | 1.73 | 1.70 |
| B block ratio | 2.33 | 2.36 | 2.33 |
| A parity percentile | 68% | 69.5% | 68% |
| B parity percentile | 96% | 94% | 96% |

With seed 4 every printed digit reproduces. All 18 rows of checks.csv pass. No check fails.
No JS value is printed by T135, so none could be checked; they are in loaders.csv.

## Committed loader (braces kept)

Seed 4.

| Value | A | B |
|---|---:|---:|
| Lines | 891 | 2,058 |
| Parity ratio | 0.99 | 1.47 |
| Block ratio | 1.71 | 2.05 |
| Parity percentile | 53% | 93.5% |

The line counts do not match under it. The call still holds.

## First pass

The blind pass took JS over whole words, kept every token and shuffled parity labels within
each line. It gave 910 and 2,067 lines, parity 1.01 and 0.99, block 1.03 and 1.01. It missed
the logged values. T135 does not say what the JS is taken over.

## Unstated steps

unstated.csv lists them with the effect of each alternative. Two matter for the reading.
These toggles were run after the values were seen and are exploratory.

- The measure is over glyph counts, not words. Over whole words both splits sit near 1
  (A 1.00 and 1.04, B 0.99 and 1.01), so there is no word-level contrast or gradient to see.
- Over the first glyph of each word, B's parity ratio is 2.41 against a block ratio of 2.11,
  which reverses B's side of the call.

## Text

No numerical slip found in the T135 section, its task row or F133. results/t135_137.md:1-8
does not say that the contrast is over glyph counts, and F133 carries no note that its numbers
need the reader that dropped brace letters.

Dante and Latin verse controls were out of scope and are taken as printed.

## Commands

Run from the worktree root, Python 3.14, one process at nice 10. All exited 0.

| Command | Output |
|---|---|
| `nice -n 10 python3.14 -I -B scripts/t1408_recount.py` | blind.csv |
| `nice -n 10 python3.14 -I -B scripts/t1408_review.py` | checks.csv, loaders.csv, variants.csv |
| `nice -n 10 python3.14 -I -B scripts/t1408_review.py <scratch>/run2` | second run |
| `nice -n 10 python3.14 -I -B scripts/t1408_recount.py <scratch>/blind3.csv` | second run |

`cmp` of each second run against the committed CSV exited 0.
