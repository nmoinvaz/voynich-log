# T899 · Unreadable marks on shared word slots

**Undecided, exploratory.** The [registered test](plan.md) finds higher odds
of an unreadable mark on label words in both files. Only ZL3b reaches the
one-sided threshold. IT2a falls one mark short of its cutoff. The full-sample
T898 association remains plausible in both readings. These are two readings of
the same manuscript, so the difference in significance cannot establish a
difference between transcribers.

## Matched comparison

Both files use the same slots. Each file supplies its own exact glyph lengths,
so the informative strata can differ. A stratum is one page and word length
with both kinds of words and variation in marking. Only these strata contribute
to the conditional test. The [scores](score.csv) include Mantel–Haenszel odds ratios.

| Reading | Strata | Marked labels | Marked running words | Expected marked labels | Odds ratio | Upper p |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b | 13 | 8/52 | 8/213 | 3.72 | 3.93 | .00997 |
| IT2a | 12 | 8/52 | 9/154 | 4.99 | 2.94 | .06500 |

### Where the marks coincide

Only four of the twenty shared label slots marked by either file have a question
mark in both. This [comparison](agreement.csv) uses all shared slots. A mark
anywhere in a word counts once. An index match can pair different spans of ink,
and the marks may occupy different glyph positions.

| Text | Shared slots | Both | ZL3b only | IT2a only | Neither |
|---|---:|---:|---:|---:|---:|
| Labels | 928 | 4 | 9 | 7 | 908 |
| Running | 23,727 | 14 | 36 | 22 | 23,655 |

### Coverage

The [inventory](coverage.csv) starts with each file's T898 eligible words.
Missing loci include fRos, which IT2a lacks. The largest loss in running text
comes from unequal word counts. No words were lost to duplicate or mismatched
locus families. Positions in a line can shift even when its total count agrees.

| Reading | Text | Eligible | Other locus absent | Count mismatch | Other word excluded | Shared |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | Labels | 1,180 | 168 | 84 | 0 | 928 |
| IT2a | Labels | 1,046 | 1 | 101 | 16 | 928 |
| ZL3b | Running | 34,878 | 50 | 11,101 | 0 | 23,727 |
| IT2a | Running | 34,491 | 0 | 10,619 | 145 | 23,727 |

Matching removes unequal coverage from the comparison. It can also remove hard
cases. Neither the missing slots nor a transcriber's reason for marking a word
can be inferred from the retained sample.

## Checks

The [gate](gate.csv) at d06a6023 preceded scoring. The wrong-index mutation
failed the paired fixture. The inventory matched T898 and both [margin](margins.csv)
hashes matched the pilot. The [trials](trials.csv) and exact probabilities passed.
Sixfold odds were needed for the power check. Smaller effects can go undetected.

| Reading | Cutoff | Exact null | Null calls / 200 | Exact power at 6× | Plant calls / 200 |
|---|---:|---:|---:|---:|---:|
| ZL3b | 7 | .0407 | 6 | .9174 | 186 |
| IT2a | 9 | .0186 | 3 | .8688 | 181 |

## Replay

Use the task branch from its root with the project Python. The score step rechecks
the saved controls before counting. It verifies each exact tail by counting ways
to assign target slots to flags. This second enumeration shares the input strata
and counts with the first. All saved tables reproduced byte for byte.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t899_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t899_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

Omit `--verify` to regenerate the tables. The deliberate error must fail.

```sh
nice -n 10 python3 -I -B scripts/t899_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=index
```
