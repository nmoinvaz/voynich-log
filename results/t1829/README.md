# T1829 citation review

**Pass.** The [review table](citations.csv) covers all 26 saved T1824
locations exactly once across 17 original findings. Every proposed value
appears in its linked correction text. The document and ledgers at
5f7e5eb9 stayed unchanged. No manuscript score applies.

| Decision | Occurrences |
|---|---:|
| Keep | 10 |
| Update | 3 |
| Unclear | 13 |

## Proposed changes

Apply the wording in the replacement column to the affected claim only.
Preserve the rest of each entry, including its historical context.

| Line | Column | Original | Later | Scope |
|---:|---:|---|---|---|
| 435 | 179 | F615 | F617, F628 | Distinguish the original setup from the later comparison using the same deck. |
| 453 | 326 | F658 | F664 | Qualify the split-share match by sample size. |
| 496 | 304 | F722 | F731 | Replace the open question with the separate outcomes for the two cases. |

The [plan](plan.md) treats each occurrence independently. For example,
F401 appears twice in a discussion of plumes. F691 revises a different
mark, so neither occurrence has a clear replacement. The changelog
explicitly names that correction and can stay.

## Verification

The positive [controls](controls.txt) ran before the review. Two runs
produced byte-identical tables, [verification reports](check.txt),
control reports and exit codes. The checker reads the original ledger
to verify the text and numbers. It excludes citation IDs from numeric
evidence. The decisions and the meaning of the wording rely on editorial
review.

From the checkout root, set `PY` to the interpreter. The builder prints
the CSV to standard output. The checker accepts an optional table path
and defaults to the committed table.

| Command | First exit | Second exit |
|---|---:|---:|
| `nice -n 10 "$PY" -B scripts/t1829_controls.py` | 0 | 0 |
| `nice -n 10 "$PY" -B scripts/t1829_build.py` | 0 | 0 |
| `nice -n 10 "$PY" -B scripts/t1829_check.py` | 0 | 0 |

| Fixture | Checker exit |
|---|---:|
| Missing occurrence | 1 |
| Duplicate occurrence | 1 |
| Value from the old finding alone | 1 |
| Digits from a citation ID alone | 1 |
| Altered source text | 1 |
| Valid repeated citation at distinct locations | 0 |

A failed table check returns 1. Unreadable or malformed input returns 2.
