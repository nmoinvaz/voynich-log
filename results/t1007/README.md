# T1007 · Unreadable marks by page quarter

**Supported.** In both readings, more lines with a question mark fall
in the outer quarters of the running text than expected after matching
on page, length band and explicit paragraph end. IT2a reaches its
cutoff exactly. One fewer outer flag at fixed margins would put it
below the threshold.

| Reading | Informative pages | Cells | Marked lines | Outer observed | Outer expected | Cutoff | Upper p |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 33 | 42 | 56 | 35 | 25.91 | 33 | .00666 |
| IT2a | 25 | 29 | 37 | 23 | 17.42 | 23 | .03482 |

The [score](score.csv) uses the first and last floor(n/4) paragraph
records on each page together. The conditional null exchanges flags
within each cell. The p values are exact inclusive upper tails,
rounded here. The two readings cover the same manuscript. Their
p values should not be combined as independent evidence.

## Coverage and descriptive counts

Each band shows marked lines divided by all nonempty lines in that band.
Several question marks on a line count once.

| Reading | Sample | Pages | Cells | Top | Middle | Bottom | All |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | Full | 162 | 798 | 20/831 | 25/1,904 | 20/831 | 65/3,566 |
| ZL3b | Informative | 33 | 42 | 19/154 | 21/345 | 16/115 | 56/614 |
| IT2a | Full | 162 | 815 | 12/831 | 15/1,903 | 15/831 | 42/3,565 |
| IT2a | Informative | 25 | 29 | 12/79 | 14/173 | 11/57 | 37/309 |

Only cells with both outer and middle lines and variation in flag
status can change the result. [Coverage](coverage.csv) shows the
change in sample. The [cell table](cells.csv) uses zero-based length
bands of ten native units and an end bit for `<$>`.

Line rank approximates vertical position. It does not measure the
distance from the paper edge. The result concerns transcription
marks. It cannot establish physical damage, identify its cause or
distinguish top from bottom statistically. Threefold odds define
the planted control, not an estimate of the observed effect.

## Controls and replay

The [plan](plan.md) was committed before running the controls.
Both [pilot hashes](hashes.csv) matched. The [gate](gate.csv) and
[synthetic draws](trials.csv) were committed at ef4dd48e before
counting the observed outer flags.

| Reading | Exact null size | Null calls / 200 | Exact power at 3× | Plant calls / 200 |
|---|---:|---:|---:|---:|
| ZL3b | .02888 | 7 | .97046 | 190 |
| IT2a | .03482 | 6 | .89316 | 179 |

The controls checked every placement of three marked lines among
eight nonempty records on a nine-record page, including reversal.
Both scripts rejected both mutations. T862's convolution allocates
flags to bands. T898's companion check allocates outer slots among
flagged and unflagged lines. They use the same cell counts and
agreed on the exact tails. Both stages replayed byte for byte.

Run from the branch root with the cached sources and Python with
NumPy available to the shared imports. Omit `--verify` to regenerate
the named stage. Scoring always verifies the committed gate.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
PY="$HOME/Source/negative-mass/.venv/bin/python3"
nice -n 10 "$PY" -I -B scripts/t1007_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 "$PY" -I -B scripts/t1007_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

Each deliberate mutation must exit nonzero at the corresponding
synthetic check.

```sh
nice -n 10 "$PY" -I -B scripts/t1007_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=quarter
nice -n 10 "$PY" -I -B scripts/t1007_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=mark
nice -n 10 "$PY" -I -B scripts/t1007_score.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=quarter
nice -n 10 "$PY" -I -B scripts/t1007_score.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=mark
```
