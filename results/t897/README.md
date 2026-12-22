# T897 · Word disagreement at the right margin

**Refuted at the gated size under the [registered rule](plan.md).** The primary
comparison gave five more last-word disagreements than expected. The observed
count fell two short of the one-sided cutoff. A smaller increase remains plausible.
These results cannot measure whether the scribe ran out of room.

## Results

A disagreement means that the whole word differs at the same slot. Each comparison
uses the same ZL3b and IT2a readings. The feature source determines which words
match on exact glyph length and T745 classes of the first and last glyph on each page.
Only the first row decides. The odds ratios are Mantel–Haenszel estimates.
The [full table](score.csv) includes matched and unmatched counts.

| Features | Target vs internal | Informative strata | Target flags | Expected | Odds ratio | Upper p |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | Last | 78 | 29/83 | 23.99 | 1.390 | .1187 |
| IT2a | Last | 75 | 28/84 | 22.81 | 1.408 | .1094 |
| ZL3b | First | 71 | 28/88 | 25.83 | 1.155 | .3286 |
| IT2a | First | 78 | 30/91 | 30.03 | .998 | .5485 |
| ZL3b | Last, T653 subset | 76 | 29/81 | 24.07 | 1.383 | .1223 |
| IT2a | Last, T653 subset | 74 | 27/83 | 22.47 | 1.352 | .1430 |
| ZL3b | Last, balanced shifts removed | 78 | 29/83 | 23.91 | 1.399 | .1144 |
| IT2a | Last, balanced shifts removed | 73 | 28/82 | 22.42 | 1.453 | .0892 |

### Coverage

Of T847's 1,960 count-matched lines, 1,780 had at least three slots and fully
readable text in both files. Equal counts permit compensating splits and joins.
Removing T847's three known balanced shifts has little effect. Other shifts may
remain where glyph streams differ. Excluded lines could have different error rates.

| Position | Disagreements | All eligible slots |
|---|---:|---:|
| First | 115 | 1,780 |
| Internal | 555 | 10,519 |
| Last | 119 | 1,780 |

Informative strata have both positions and variation in agreement. Their flag
fractions cannot estimate overall disagreement rates. The conditional test
assumes that flags can exchange within strata. One disputed division can affect
several flags, so this assumption may fail.

### Controls

The [gate](gate.csv) was committed at c792333f before scoring. All source hashes
and parent keys matched T847. Self-copies agreed everywhere. A planted change
switched ends on reversal. The wrong-end mutation failed. Both tests recovered
the frozen [margins](margins.csv) and passed the [synthetic checks](trials.csv).

| Features | Cutoff | Exact null | Null calls / 200 | Power at doubled odds | Plant calls / 200 |
|---|---:|---:|---:|---:|---:|
| ZL3b | 31 | .0454 | 8 | .8584 | 169 |
| IT2a | 30 | .0410 | 5 | .8485 | 168 |

## Replay

Use the task branch from its root with the project Python. The score step rechecks
the saved controls before counting. It verifies each exact tail by counting ways
to assign target slots to flags. This second enumeration shares the input strata
and counts with the first. All saved tables reproduced byte for byte.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t897_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t897_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

Omit `--verify` to regenerate the tables. The deliberate error must fail.

```sh
nice -n 10 python3 -I -B scripts/t897_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=end
```
