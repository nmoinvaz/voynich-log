# T900 · Unreadable marks at word edges

**Refuted at the gated size under the [registered rule](plan.md).** In both
readings, edge marks outnumber the expectation from word length. Neither
count reaches the one-sided threshold. ZL3b falls one short and IT2a three
short. A smaller tendency toward word edges remains possible.

## Results

Use paragraph words containing exactly one question mark and at least three
atomic glyphs. Given a word of length n with a single mark placed uniformly,
the chance it lies at either end is 2/n. The test sums these edge events across
words. The [scores](score.csv) include the separate ends and numeric-only
pages as descriptive comparisons. Only the two all-page rows decide.

| Reading | Pages | Words | First | Internal | Last | Edges | Expected edges | Upper p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | All | 66 | 16 | 31 | 19 | 35 | 28.94 | .0766 |
| IT2a | All | 44 | 17 | 20 | 7 | 24 | 20.52 | .1772 |
| ZL3b | Numeric | 64 | 15 | 30 | 19 | 34 | 28.14 | .0808 |
| IT2a | Numeric | 44 | 17 | 20 | 7 | 24 | 20.52 | .1772 |

The direction within the edge positions differs between files. IT2a has more
initial than final marks and ZL3b has slightly more final than initial marks.
No separate directional hypothesis was tested. Omitting fRos removes two
eligible words in ZL3b. IT2a lacks that page.

Each question mark contributes one unit, even if the amount of unreadable ink
varies. The null assumes independent placements conditional on the [lengths](lengths.csv).
Where a transcriber places word breaks could affect both the measured length
and whether a mark appears at an edge.

## Checks

The [gate](gate.csv) at d8677808 preceded scoring. Exhaustive placements on
synthetic words recovered both null and weighted distributions. The deliberate
loss of last-position marks failed the reversal fixture. Both sets of frozen
lengths matched the pilot, and both [simulation checks](trials.csv) passed.

| Reading | Cutoff | Exact null | Null calls / 200 | Exact power at 3× | Plant calls / 200 |
|---|---:|---:|---:|---:|---:|
| ZL3b | 36 | .0461 | 10 | .9952 | 200 |
| IT2a | 27 | .0315 | 2 | .9480 | 186 |

## Replay

Use the task branch from its root with the project Python. The score step rechecks
the saved controls before counting. It verifies each exact tail by updating the
upper-tail probabilities directly one word at a time. Both calculations share
the parsed lengths and the edge count. All saved tables reproduced byte for byte.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t900_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t900_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

Omit `--verify` to regenerate the tables. The deliberate error must fail.

```sh
nice -n 10 python3 -I -B scripts/t900_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=last
```
