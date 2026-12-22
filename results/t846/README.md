# T846 · Control stop on the fill comparison

[Issue 449](https://github.com/nmoinvaz/voynich-log/issues/449) · [Plan](plan.md) ·
[Gate](gate.csv) · [Diagnosis](diagnosis.csv) · [Trials](trials.csv)

**Untestable.** All four samples fell below the required detection rate.
No observed clear, drawing, T or S score or contrast was computed. This
leaves the cause of T841's pooled result open.

| Reading | Sample | Mean planted R | Significance alone | Both criteria | Negative calls |
|---|---|---:|---:|---:|---:|
| ZL3b | Clear | .1050 | 94 | 58 | 0 |
| ZL3b | Drawing | .1062 | 99 | 56 | 0 |
| IT2a | Clear | .1063 | 96 | 63 | 0 |
| IT2a | Drawing | .0966 | 92 | 43 | 0 |

Each arm used 100 trials. The gate required at least 80 plant detections
and at most 10 negative calls per sample. Each call required p ≤ .05 and
R ≥ .10. The .35 correlation used to assign ranks produced an average
reduction near the decision threshold itself. Every planted trial that
reached the size threshold also passed the significance test.

## Frozen samples

Use the [T786 panel assignments](panels.csv) and each reading's own P
paragraphs. The [inventory](inventory.csv) matches T841 exactly. Classes
use literal drawing interruptions anywhere in the full paragraph.
Clear combines unmarked text and recipe paragraphs. Drawing requires
a mark and illustration type H, B, P or C. These are proxies.

| Reading | Sample | Pages | Paragraphs | Interior pairs |
|---|---|---:|---:|---:|
| ZL3b | Clear | 23 | 47 | 341 |
| ZL3b | Of which T | 6 | 19 | 125 |
| ZL3b | Of which S | 17 | 28 | 216 |
| ZL3b | Drawing | 79 | 90 | 520 |
| ZL3b | Excluded | 74 | 121 | 767 |
| IT2a | Clear | 23 | 48 | 339 |
| IT2a | Of which T | 6 | 19 | 124 |
| IT2a | Of which S | 17 | 29 | 215 |
| IT2a | Drawing | 75 | 85 | 458 |
| IT2a | Excluded | 73 | 125 | 791 |

Page counts can overlap between retained and excluded paragraphs.
[Sample sizes](samples.csv) and control statistics use only sorted
interior lengths from the manuscript. The [toy](toy.csv) checked tied
permutations, reversal, breaks and synthetic page contrasts. The deliberate
bootstrap error was caught. Adding diagnostic tables and using an exact
rational threshold left the original control files byte-identical.

## Replay

From the worktree root with the project dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t846_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The expected exit is nonzero with `ValueError: untestable` after verifying
every CSV. Omit `--verify` to regenerate. Replace it with `--mutate=page`
to trigger a separate intentional fixture failure.
