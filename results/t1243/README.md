supported

# T1243: replay of T826

Issue 846. [Plan](plan.md), [replayed files](replay/), [run log](replay/run.log).

T826's committed scripts, unchanged, give the same five CSV files and status
file, byte for byte. Every number checked in the T826 result file and in F911
matches. The gate fails again (ZL3b 78 and IT2a 71 plant detections of 100,
bar 80), so the old finding "untestable" stands.

## Run

The full replay ran; no subset. Base commit f4205b5d, in a throwaway local clone
under /private/tmp/claude-501/ with the old CSV and status files moved aside, so
the scripts wrote fresh ones without touching results/t826. No script was
changed or copied. Data: ~/Source/voynich-log/dl. One process.

`PY="nice -n 10 uv run -q --no-project --with numpy python -I -B"`

| Command | Exit | Seconds |
|---|---:|---:|
| `$PY scripts/t826_position.py ~/Source/voynich-log/dl` | 0 | 1 |
| `$PY scripts/t826_gate.py ~/Source/voynich-log/dl` | 0 | 13 |
| `$PY scripts/t826_gate.py ~/Source/voynich-log/dl --verify` | 0 | 16 |
| `$PY scripts/t826_position.py ~/Source/voynich-log/dl --mutate=weights` | 1 (expected) | 1 |
| `$PY scripts/t826_position.py ~/Source/voynich-log/dl --mutate=ties` | 1 (expected) | 0 |

## Files

| File in replay/ | Against results/t826 |
|---|---|
| anchors.csv | byte-identical |
| coverage.csv | byte-identical |
| gate.csv | byte-identical |
| toy.csv | byte-identical |
| trials.csv | byte-identical |
| status.txt | byte-identical |

## Numbers

Logged values are from results/t826/README.md, and F911 where it repeats them.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| ZL3b negative calls of 100 | 6 | 6 | yes |
| ZL3b plant detections of 100 | 78 | 78 | yes |
| IT2a negative calls of 100 | 3 | 3 | yes |
| IT2a plant detections of 100 | 71 | 71 | yes |
| Bar: negatives at most, plants at least | 10, 80 | 10, 80 (in the script) | yes |
| Gate, ZL3b and IT2a | fail, fail | fail, fail | yes |
| Status | untestable | untestable | yes |
| Plant probability per string | .75 | .75 (in the script) | yes |
| Shuffles per trial | 999 | 999 (in the script) | yes |
| Pages with repeats, ZL3b, IT2a | 33, 31 | 33, 31 | yes |
| Distinct repeated strings | 54, 50 | 54, 50 | yes |
| Repeated slots | 120, 112 | 120, 112 | yes |
| Slots with another position available | 109, 102 | 109, 102 | yes |
| Pages with one repeated slot | 11, 10 | 11, 10 | yes |
| Cross-page occurrence pairs | 82, 75 | 82, 75 | yes |
| Pairs with both ends on singleton pages | 0, 2 | 0, 2 | yes |
| Fixed fraction of pair weight | 0, 2/75 | 0, 2/75 | yes |
| Upper bound on the rest of D | 1, 73/75 | 1, 73/75 | yes |
| Toy assignments enumerated | 12 | 12 | yes |
| Broken weights and tie handling rejected | both | both | yes |

The anchor checks (T790 counts and X, T805 B distinct counts, T824 shared
slots, 89 in B and 34 in A) pass inside the script, and anchors.csv is
identical. No observed distance, null mean, effect or p-value was computed, as
logged: the gate script draws only synthetic assignments.

## Disagreements

None, and no rounding slips.
