# T853 · Do gallows inside words line up on neighboring lines?

[Issue 456](https://github.com/nmoinvaz/voynich-log/issues/456) · [Plan](plan.md) ·
[Results](score.csv) · [Matched offsets](hits.csv) · [Permutation counts](draws.csv)

**Refuted at the gated strength.** Neither pooled reading reached the
registered upper-tail threshold. Both counts were slightly above their
conditional expectations. Smaller effects remain possible. The larger
excess in section A of ZL3b did not recur in IT2a. Only pooled rows decide.

| Reading | Scope | Eligible offsets | Paired gallows | Expected | Ratio | Upper-tail p |
|---|---|---:|---:|---:|---:|---:|
| IT2a | Pooled | 18,911 | 642 | 629.75 | 1.019 | .2740 |
| ZL3b | Pooled | 16,856 | 584 | 557.54 | 1.047 | .0816 |
| IT2a | A | 3,266 | 89 | 88.78 | 1.002 | .5071 |
| IT2a | B | 15,645 | 553 | 540.97 | 1.022 | .2646 |
| ZL3b | A | 2,977 | 94 | 78.81 | 1.193 | .0161 |
| ZL3b | B | 13,879 | 490 | 478.73 | 1.024 | .2640 |

## Alignment and null

Use each reading's consecutive P lines in a single explicit T794 paragraph.
Require fully readable words and no drawing breaks on either line. Use
every word in placing offsets from zero, counting each EVA glyph and
space as one. Treat bench gallows as one glyph. Exclude the first and
last words and each word's first and last glyphs on both sides. Compare
only exactly shared offsets. This geometry approximates positions from
transcription. It cannot establish physical alignment in the images.

Hold the upper flags fixed. Exchange lower flags within page, horizontal
fifth of the lower line and parity of its native P-line ordinal. Parity
is assigned before any exclusions so a line cannot occur on both sides
within one stratum. With u upper gallows and l lower gallows among n
positions, the expected count is u times l divided by n. Sum these values
and draw independent hypergeometric overlap counts for each stratum.
Each pooled draw sums the two section draws. The p-value includes ties
and adds one to both counts over 9,999 permutations.

## Controls and verification

The [gate](gate.csv) and eligible offsets were committed at `83d8303b`
before counting any actual paired gallows. Controls used only the
[IT2a](IT2a_margins.csv) and [ZL3b](ZL3b_margins.csv) margins.
The [trials](trials.csv) assigned lower flags without replacement.
Assignments were uniform for negatives. Plants gave positions under
an upper gallows three times the weight of other eligible positions.

| Reading | Strata | Negative calls | Planted detections |
|---|---:|---:|---:|
| IT2a | 1,349 | 4/100 | 100/100 |
| ZL3b | 1,296 | 3/100 | 100/100 |

Both readings met the limit of ten negative calls and minimum of eighty
detections. The [toy](toy.csv) exhausts the assignments in a small case.
Break, self-match and compound checks passed. Removing spaces deliberately
failed the offset check.

A second implementation used the same T442 input parser but reconstructed
each line as a flat array of glyph and space positions. It reproduced all
[IT2a slots](IT2a_slots.csv), [ZL3b slots](ZL3b_slots.csv), hits, expected
counts and tails. Every table replayed byte for byte.

## Reproduction

From the worktree root with the project dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t853_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t853_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t853_check.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Omit `--verify` to regenerate. Replace it with `--mutate=space` on the
gate command for the intentional failure.
