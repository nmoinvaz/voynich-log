# T847 · Word positions on lines with equal counts

[Issue 450](https://github.com/nmoinvaz/voynich-log/issues/450) · [Plan](plan.md) ·
[Scores](score.csv) · [Line inventory](lines.csv) · [Changed offsets](offsets.csv)

**Supported within the comparable samples.** Fewer than 1% of word slots
in every comparison cover different glyph spans. The restricted samples
exclude lines where the readings give different glyphs or either reading
has an unreadable word. The result does not establish positional agreement
on excluded lines.

| Parent | Against ZL | Eligible lines | Affected lines | Slots | Different spans | Rate | Different starts | Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| T653 | IT2a | 1,221 | 3 | 9,097 | 14 | 0.154% | 11 | 0.121% |
| T653 | GC2a | 1,162 | 6 | 8,592 | 31 | 0.361% | 25 | 0.291% |
| T709 | IT2a | 1,251 | 3 | 9,213 | 14 | 0.152% | 11 | 0.119% |
| T709 | GC2a | 1,179 | 6 | 8,609 | 31 | 0.360% | 25 | 0.290% |

Every [affected line](groups.csv) has a split compensated by a merge
elsewhere. No affected line consists solely of equal-count cut shifts.
A single compensating pair can change the index of intervening words.
The T653 sample falls within T709, so the rows overlap.

## Coverage

| Parent | Against ZL | Parent lines | ZL only unreadable | Other only unreadable | Both unreadable | Different stream |
|---|---|---:|---:|---:|---:|---:|
| T653 | IT2a | 1,876 | 70 | 7 | 8 | 570 |
| T653 | GC2a | 1,876 | 37 | 160 | 41 | 476 |
| T709 | IT2a | 1,960 | 100 | 8 | 14 | 587 |
| T709 | GC2a | 1,960 | 56 | 189 | 58 | 478 |

[Coverage](coverage.csv) also gives lost slot counts. ZL is left and the
other file is right. T709 requires equal positive counts across the three
readings. T653 also requires a readable opening and at least one later
readable word position across all three. The stricter stream check uses
only the two files in each comparison. GC2a uses the pooled T637 conversion.

Parse compounds within each word and then concatenate as in T681. Compare
zero-based half-open glyph offsets at each one-based word position. A
difference at either end changes the span. For the T722 classification,
partition at shared cuts. Unequal token counts in any such interval imply
a compensating difference elsewhere because the line totals agree.

## Checks and replay

[Gate](gate.csv) committed at `665e52fe` before scoring. Both [parent
samples](parents.csv) matched by section. All readable self-copies had
zero mismatches. The [plants](trials.csv) recovered the exact shifted slots
in both directions and distinguished 1% from 1.2% in every trial. A deliberately
dropped offset failed. The separate check used T681's sequence function
and reconstructed affected slots from the two neighbors of each changed
cut, agreeing exactly. It shares the input reader and glyph tokenizer.
All output tables replayed byte for byte. Earlier study scores were left alone.

From the worktree root with the project dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t847_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t847_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t847_check.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Omit `--verify` to regenerate. Replace it with `--mutate=boundary` on the
gate command for the intentional failure.
