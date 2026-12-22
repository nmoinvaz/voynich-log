# T852 · How stable is GC2a's transcription table across quires?

[Issue 455](https://github.com/nmoinvaz/voynich-log/issues/455) · [Plan](plan.md) ·
[Quire results](score.csv) · [Changed occurrences](changes.csv) · [Unit changes](units.csv)

**Supported.** Omitting each quire from the table used to transcribe its
own GC2a words changed 0.409% of occurrences overall, below the 1% limit.
Every change involved readability. No word readable under both tables
changed spelling. Quire C was the only individual quire above 1%.
The rule applies to the pooled denominator.

| Occurrences | All tagged | Quire C |
|---|---:|---:|
| Native P words | 36,663 | 1,440 |
| Originally unreadable | 685 | 58 |
| Readable spelling changed | 0 | 0 |
| Lost readability | 41 | 1 |
| Gained readability | 109 | 16 |
| Total changed | 150 | 17 |
| Changed share | 0.409% | 1.181% |

The original unreadables are part of the denominator. A net gain in
readability does not establish that a reading is correct. The audit
measures stability of the notation conversion only. Both references
still supply examples from the other quires.

## Selection and checks

The [panel map](panels.csv) uses T786's ZL ref_Q for every source.
Every GC2a P word had a quire tag. K and L had no GC2a P words, so their
percentages are blank. The [fold assignments](folds.csv) record the
training split and a digest of the selected pair indices. Per-quire
[occurrence files](folds/) record the word index from one and both
readability flags, without the transcription text.

| Inventory or check | Result |
|---|---:|
| Native P lines | 4,119 |
| Untagged words | 0 |
| Available ZL then IT2a pairs | 37,541 |
| Pairs in each fit | 15,000 |
| Tagged quires | 18 |
| Quires with P words | 16 |
| Mapped units in original pooled table | 54 |
| Self-render changes | 0 |

Reproduce T442b's original sample by index with Random(4420). Append
the shuffled unused indices using the same generator. Exclude each
quire from both references and take the first available pairs up to
the original cap. Use T442b's unmodified fit and rendering functions.
Compare whole lowercase a–z words, treating all other renderings as
one unreadable state.

The [gate](gate.csv) committed at `c4825b2e` reproduced the archived
table exactly. A synthetic symbol found only in the omitted quire fell
back to unreadable. All [shuffled fixtures](trials.csv) matched the exact
offsets, directions and decisions at and just over 1%. The intentional
offset deletion failed. No training index leaked into its held-out quire.

A separate check reconstructed the indices with labeled pairs and
rendered the native tokens from the saved unit differences. It shares
the T442b loaders, pair extractor and original table. All index digests,
occurrence states and totals agreed. All files replayed byte for byte.

## Reproduction

From the worktree root with the [original inputs](sources.csv) and project
dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t852_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t852_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t852_check.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Omit `--verify` to regenerate. Replace it with `--mutate=offset` on the
gate command for the intentional failure.
