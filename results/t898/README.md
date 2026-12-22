# T898 · Unreadable marks in labels and running text

**Supported.** In both readings a label word is more likely than a running word
of the same glyph length on the same page to contain a question mark. Omitting
the rosettes page strengthens the ZL association. IT2a lacks that page.

This matters for studies restricted to readable words. The two kinds of text lose
words at different rates. The result cannot establish how much any particular
study is affected, why a transcriber used a mark, or whether the ink is damaged.

## Results

The [registered test](plan.md) conditions on the number of marks at each page
and exact word length. A word with several question marks counts once. Each mark
adds one glyph to its length. Only strata with both kinds of words and variation
in marking contribute. The [scores](score.csv) give Mantel–Haenszel odds ratios
and exact one-sided probabilities. The all-page rows decide.

| Reading | Pages | Informative strata | Label flags | Running flags | Expected label flags | Odds ratio | Upper p |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | All | 26 | 16/198 | 19/514 | 11.54 | 2.093 | .0336 |
| IT2a | All | 20 | 18/138 | 27/599 | 12.76 | 2.868 | .0158 |
| ZL3b | Without fRos | 22 | 11/89 | 17/485 | 5.96 | 3.006 | .0104 |
| IT2a | Without fRos | 20 | 18/138 | 27/599 | 12.76 | 2.868 | .0158 |

ZL is exactly at the decision cutoff. The fourfold effect was the power target.
The measured odds ratios are smaller. The two readings cover much of the same
ink and may share conventions. Conditional exchange assumes that marks are
interchangeable within each page and length stratum. Local damage or clusters
of difficult words could break that assumption.

### Coverage before matching

| Reading | Pages | Label flags / words | Running flags / words |
|---|---|---:|---:|
| ZL3b | All | 21/1,180 | 98/34,878 |
| IT2a | All | 23/1,046 | 80/34,491 |
| ZL3b | Without fRos | 16/1,026 | 96/34,839 |
| IT2a | Without fRos | 23/1,046 | 80/34,491 |

Both numeric-only reruns matched the corresponding rows without fRos, locus for
locus and score for score. This sample allows singleton words and question marks.
T840 counted only eligible readable labels under a different filter.

### Controls

The initial power pilot overlooked that vx.glyphs skips question marks. The
[corrected margins](margins.csv) were fixed before filing. No observed split
was examined during calibration. The [gate](gate.csv) was committed at e4f67232
before scores. The fRos inventory matched T883. Forced marks switched sides on
reversal and the dropped-mark mutation failed. The [trials](trials.csv) met
both simulation thresholds.

| Reading | Cutoff | Exact null | Null calls / 200 | Power at fourfold odds | Plant calls / 200 |
|---|---:|---:|---:|---:|---:|
| ZL3b | 16 | .0336 | 5 | .9049 | 180 |
| IT2a | 17 | .0431 | 5 | .9419 | 191 |

## Replay

Use the task branch from its root with the project Python. The score step rechecks
the saved controls before counting. It verifies each exact tail by counting ways
to assign target slots to flags. This second enumeration shares the input strata
and counts with the first. All saved tables reproduced byte for byte.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t898_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t898_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

Omit `--verify` to regenerate the tables. The deliberate error must fail.

```sh
nice -n 10 python3 -I -B scripts/t898_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=mark
```
