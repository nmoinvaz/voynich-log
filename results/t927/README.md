# T927 · Labels between consecutive paragraph lines

**Refuted.** The share of opener pairs spanning a non-P record exceeds
1% in both readings. All such records are labels. Both producers use
the same edges in each reading, so their agreement is built into the
sample. This is a file-order result. It cannot establish where a label
sits on the physical page or whether any opening statistic changes.

| Producer | Reading | Edges | Interrupted | Share | Intervening labels | Edges skipping P |
|---|---|---:|---:|---:|---:|---:|
| T658 | ZL3b | 3,311 | 38 | 1.148% | 39 | 1 |
| T707 | ZL3b | 3,311 | 38 | 1.148% | 39 | 1 |
| T658 | IT2a | 3,277 | 37 | 1.129% | 38 | 0 |
| T707 | IT2a | 3,277 | 37 | 1.129% | 38 | 0 |

## Where the interruptions occur

[Exact endpoint matches](overlap.csv) show that every interrupted IT2a
edge is also interrupted in ZL. This descriptive cross-check uses both
printed endpoint locators, including their position and type codes.
The large contribution from f49v accounts for most interruptions in each
reading. On f75v, one edge from record 7 to 10 spans two labels in each
reading and counts once.

| Page | ZL3b interrupted | IT2a interrupted | Same endpoint locators |
|---|---:|---:|---:|
| f11v | 1 | 0 | 0 |
| f49v | 23 | 23 | 23 |
| f75v | 5 | 5 | 5 |
| f76r | 9 | 9 | 9 |

The extra ZL interruption spans label f11v.5. Separately, the ZL reader
omits f84v.50 between f84v.49 and f84v.51. Removing the braces there
leaves an apostrophe, so the only word fails the producer's lowercase
filter. This is a P record and contributes nothing to the interruption
numerator. No R, C or other non-P family intervenes.

| T707 bin | ZL3b interrupted / edges | IT2a interrupted / edges |
|---|---:|---:|
| First to second | 4 / 711 | 4 / 717 |
| Second to third | 4 / 649 | 4 / 648 |
| Middle | 26 / 1,459 | 25 / 1,420 |
| To last, after earlier bins | 4 / 492 | 4 / 492 |

[Summary](summary.csv) and [page-level bins](pages.csv) include zeros.
[Affected edges](affected.csv) and [record details](records.csv) use
one-based source file rows. Those two files list the shared edges once
per reading. The [decision](call.csv) uses the full pooled denominators.

## Checks

The [plan](plan.md), [fixtures](fixtures.csv) and [native comparison](gate.csv)
were committed at 55068801 before counting. The audit shares the T385
cleaner, glyph tokenizer, page metadata and opening classes with the
project readers. It attaches source positions before filtering, then
checks every retained row against the original loader. The ordered
paragraph strings match both T658 and T707. The disjoint bin sequences
match T707 in order and reproduce its published totals. Every endpoint
mapped uniquely. A separate binary search over sorted P and non-P row
numbers checks the two counts on every edge. Both counts use the same
locator parser. No opener association was rescored.

## Deviations

The initial duplicate fixture failed with `ValueError: duplicate or comments`
before any real records were read. Its two locators used `@P0` and `+P0`.
With coordinator approval the second toy locator changed to `@P0`.
The strict equality check stayed in place. The reversed-order mutation
failed with `ValueError: ordered opener stream` as required.

On the first native check the reference selector found eight rows for a
position because it also matched the seven individual pair rows. Restricting
that lookup to the published Positions section restored the unique match.
Neither change altered the sample or decision rule.

## Replay

Use the audit branch at its root with the project Python. The commands read local
source data. The checks compare the saved tables byte for byte. Omit `--verify`
to regenerate. Keep the frozen ledger and source revisions for the inventories.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t927_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t927_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The intentional mutation must exit nonzero.

```sh
nice -n 10 python3 -I -B scripts/t927_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=order
```
