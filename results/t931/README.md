# T931 · Does the opening pattern depend on the vocabulary pool?

**Supported.** None of the 21 ordinary manuscripts met both opening thresholds
when each manuscript supplied its own vocabulary. The largest observed to
expected ratio remained 1.669 for `l` in the Paris register P1. No eligible
letter reached 2.4. Only P1's `b` met the full shortage rule.

[T929](../t929/README.md) found that changing the vocabulary moved the opening
token on more than 5% of later lines in six Herne manuscripts. Those changes
can matter for individual letters even though [F736](../t652/README.md) holds
for this sample. In H7, `k` went from more frequent than expected to less
frequent. This was the largest absolute ratio change among letters eligible
under both filters. Neither value met a decision threshold.

| Measure | Pooled | Own |
|---|---:|---:|
| Retained later lines | 84,556 | 84,455 |
| Eligible manuscript and letter combinations | 420 | 418 |
| Letters at least five SD from expectation | 17 | 25 |
| Letters meeting both excess tests | 0 | 0 |
| Letters meeting both shortage tests | 1 | 1 |
| Manuscripts with both kinds of letter | 0 | 0 |
| Largest Herne ratio | 1.575 (H12 k) | 1.583 (H4 j) |
| H7 k openings | 36 | 16 |
| H7 k expected | 25.980 | 23.433 |
| H7 k ratio | 1.386 | 0.683 |

## Which thresholds moved?

Two H2 letters, `r` and `ꝟ`, dropped below the 100-token minimum. No new
letter became eligible. The hypothetical shift for H2 `r` in the issue
assumed the letter stayed eligible. B2 `r` crossed below the 0.4 ratio
threshold and H1 `ꝟ` moved above it. Neither met the five-SD test under
either filter. Nine letters gained and one lost the five-SD flag alone.

The [letter table](letters.csv) gives all rows eligible under either
filter. The [changes](changes.csv) include eligibility, ratio or five-SD
changes. A dash means the threshold was missed. An out entry means that
the letter was ineligible and its numeric fields are blank. The call
requires both tests in the same direction. See the [manuscripts](witnesses.csv),
[decision](call.csv) and [registered rule](plan.md). Exact fractions decide
before rounding.

## Checks and scope

The [gate](gate.csv) was committed at 349e72f0 before any own-vocabulary
opening score. The native T652 screen and report and T929's saved tables
reproduced byte for byte. T929's printed “refuted” refers to its token
movement limit. Every manuscript passed the sorted-line controls.

| Control | Result |
|---|---:|
| False pairs on shuffles | 0 / 420 |
| Both planted letters recovered | 420 / 420 |
| Smallest retained sample | 1,018 |

The score also reconstructs each changed stream from T929's saved slot
edits and the original physical lines. This check shares the sources,
line roles and filter decisions. It counts first letters separately and
groups by line length and letter count to verify exact expectations,
variances and threshold calls. The toy rejects a one-count error.

T641's plants test a feasible pair in each manuscript. Power can differ
for other letters. The comparison holds admission fixed, uses later
lines only and covers the sampled works and transcription practices.
Several Herne manuscripts share scribes or works. No new adjacency
or first-line comparison was made.

## Replay

From the branch root with NumPy and the original local caches, the score
command reruns and verifies the gate before checking the result files.
Omit `--verify` to regenerate the output for the named stage.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t931_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t931_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

This intentional error must stop at the toy opening count.

```sh
nice -n 10 python3 -I -B scripts/t931_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=count
```
