# T929 · Which token starts a later line?

**Refuted.** Using only the manuscript's own interior vocabulary changes
the first retained token on more than 5% of later lines in six of T652's
21 admitted manuscripts. All six belong to the Herne collection. H2 has
the highest share. No witness crosses the 1,000 retained-line threshold.

| Witness | Physical later lines | Moves | Share | Retained before | Retained after |
|---|---:|---:|---:|---:|---:|
| H2 | 1,335 | 124 | 9.29% | 1,327 | 1,320 |
| H3 | 2,776 | 227 | 8.18% | 2,759 | 2,741 |
| H4 | 6,438 | 340 | 5.28% | 6,427 | 6,417 |
| H5 | 5,598 | 300 | 5.36% | 5,583 | 5,578 |
| H9 | 1,580 | 106 | 6.71% | 1,577 | 1,575 |
| H11 | 5,216 | 333 | 6.38% | 5,195 | 5,189 |

The [full census](summary.csv) uses integer counts to apply the limit.
H12 is close. It has 473 moves among 9,494 later lines, one below the
largest passing count of 474. The [panel share](totals.csv) is 3.66%.
The rule applies to each witness separately.

## What changed

| Movement | Lines |
|---|---:|
| First token to second | 2,918 |
| Second token to first | 84 |
| Loss of a one-token line | 102 |
| Recovery of a one-token line | 1 |
| **Total moves** | **3,105** |
| Same slot, different exclusion reason | 215 |

A word found inside another manuscript can keep a line's opening token
from being treated as an unmarked continuation. That accounts for most
changes. T641 also compares the frequency of the preceding word joined
to this one against the frequency of this word alone. Changing the pool
can reverse that comparison in either direction.

| [Reason for a move](causes.csv) | Later lines |
|---|---:|
| Kept before, excluded as rare with own vocabulary | 2,584 |
| Kept before, excluded by the join comparison | 436 |
| Excluded by the join comparison before, now kept | 85 |

| Later-line decision | Pooled vocabulary | Own vocabulary |
|---|---:|---:|
| Explicit split | 11,517 | 11,517 |
| Inferred join | 3,205 | 3,341 |
| Rare token excluded | 5,962 | 8,761 |
| Nonempty later lines | 84,556 | 84,455 |

The denominator is 84,873 alphabetic physical later lines before filtering,
including lines that lose their only token. Block starts and pilcrow lines
are outside it. The labels 1, 2 and 0 in the [transition table](transitions.csv)
mean first, second and empty. The [changes](changes.csv) use one-based
block and line ordinals within each witness. They include reason changes
without moves. No transcription text is stored.

## What this audit can establish

The [plan](plan.md) fixes T652 membership. The script keeps Lisbon's two
volumes under B3. T641 pools include non-admitted witnesses. Paris is a
single-witness pool. Berlin and Vienna use explicit marks alone. For each
of those three collections, the two passes agreed on every line. Explicit
marks take precedence in both passes across the entire panel.

This result identifies a source of sensitivity in the comparison material.
It cannot establish which reading of a split is correct. The audit did
not measure letter preferences, rerun power, change admissions or revise
F736's opening-share decision.

## Checks and deviations

The [gate](gate.csv) and [synthetic cases](fixtures.csv) were committed
at 73172d79 before the contrast. Both manifests matched. All candidate
counts, source exclusions and ordered block outputs reproduced. The
script records decisions from the original T641 and T652 cleaners,
reconstructs their output from the retained positions and checks it
against the native streams. It cross-checks the changed slots using
T663's boundary helper on the same blocks. The [call](call.csv) is
determined from the unrounded counts. Suppressing the planted join
raises `ValueError: external join`.

The first reference lookup included T641's shuffle table after the
physical counts. Both tables have nine columns. Parsing the shuffle
value 4.888 as a split count stopped the gate. Restricting the lookup
to the original physical inventory fixed the reader before any contrast.
The data, filtering rule and thresholds were unchanged.

## Replay

Use the audit branch at its root with the project Python. The commands read local
source data. The checks compare the saved tables byte for byte. Omit `--verify`
to regenerate. Keep the frozen ledger and source revisions for the inventories.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t929_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t929_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The intentional mutation must exit nonzero.

```sh
nice -n 10 python3 -I -B scripts/t929_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=join
```

The comparison always verifies the frozen gate before changing a counter.
