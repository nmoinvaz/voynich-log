# T663 · The shuffle control failed before the word-length comparison

**No verdict on line-final shortening.** Only H12 met the registered shuffle
criterion. The other 26 texts failed. The planned stop applies to the main
comparison and all secondary comparisons. No observed D was computed.

[Plan](plan.md) · [All texts, losses and controls](tables.md) · [Manuscript sources](../t652/sources.md)
· [Transcription sources](../t442/sources.md)

![Only H12 met the requirement of 18 out of 20 shuffles](t663.svg)

## Why the tolerance is hard to meet

D is a line's last length minus the mean of the other lengths, divided
by the text's word-length SD. The expected mean D under independent
within-line shuffles is exactly zero. Individual shuffles can fall well
outside the registered ±0.02 tolerance. In 20 of 27 texts the SD of a
single shuffled mean is itself larger than 0.02. The control required at
least 18 of 20 individual shuffled means inside the band in every text.

| Text | Continuing lines | SD of shuffled mean | Inside ±0.02 |
|---|---:|---:|---:|
| ZL3b A | 829 | 0.03625 | 6 / 20 |
| ZL3b B | 1,432 | 0.02697 | 9 / 20 |
| IT2a A | 820 | 0.03681 | 8 / 20 |
| IT2a B | 1,440 | 0.02690 | 10 / 20 |
| GC2a A | 780 | 0.03769 | 12 / 20 |
| GC2a B | 1,377 | 0.02731 | 15 / 20 |
| H12 | 7,299 | 0.01333 | 18 / 20 |

The null SD follows from each line's multiset of lengths. With n words,
the contrast equals n/(n−1) times the deviation of the chosen word from
the line mean, divided by the fixed text SD. Multiply each line's population
variance by the square of that scale factor, sum across lines and divide
the square root by the number of lines. This uses no observed endpoints.
It describes variation among random orders given these lines. Page
bootstrap intervals instead reflect variation from page sampling.

## Plants and exclusions

The shortening plant passed all 180 trials across the six readings by
section and three manuscripts. Starting from a fresh within-line shuffle,
the test shortened 30% of last words by the nearest whole unit to a text
SD. Donors came from words of that length in the same text. The smallest
mean decrease was 0.28428. In every trial the planted page-bootstrap
interval lay below the shuffled starting value. The table's clearance
is the starting mean minus the planted interval's upper endpoint.

The physical counts and split totals reproduced T652 for the 21 manuscripts.
For the length test each exclusion is counted only once. A line can lose
its first fragment and remain eligible. A suspected split at its right
edge excludes the entire line. A rare opener can be a genuine word, so
the vocabulary heuristic can discard complete lines. Several original
images span facing pages. Their blocks stay together in the bootstrap.
The GC conversion was learned from ZL and IT.

## Reproduction

From the worktree root, with NumPy and the T641, T652 and T442 caches,
run the commands separately. The first exits with status 1 after printing
the control stop. Its standard output matched [the report](tables.md) in
a fresh process. The second draws the control chart from that report.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t663_length.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t663_graph.py
```

Append one of these options to the first command to reproduce the earlier
deliberate failure. Each stopped at its intended check.

| Option | Check |
|---|---|
| `--mutate=edge` | Word contrast |
| `--mutate=split` | Outgoing split direction |
| `--mutate=page` | Page bootstrap weights |
| `--mutate=plant` | Planted shortening |
| `--mutate=list` | Frozen manuscript panel |
