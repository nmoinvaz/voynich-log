# T637 · The opening pattern repeats in GC2a

All twelve [registered comparisons](plan.md) passed. Words beginning in y and t open lines more
often than expected under within-line shuffling. Words beginning in ch open lines less often.
The largest relative difference from ZL was 6.73%, for t on later lines of A paragraphs.
The first lines by themselves behave differently, particularly for y.

[Shares, losses and adjacent-pair counts](t637.md) · [T442 sources, credits and terms](../t442/sources.md)

## Unreadable openers

T632 counts the first readable word. If the initial word is unreadable, a later word can become
the recorded opener. This matters most for ch. Removing those lines still passes every registered
comparison against the original ZL shares. In A, the relative difference for ch on later lines
reaches −15.79% under this restriction.

| Currier section | Lines lost | Later word promoted | ch openings from promotions / all ch openings |
|---|---:|---:|---:|
| A | 1 | 39 | 16 / 82 |
| B | 2 | 29 | 6 / 62 |

The detailed table also covers unclassified pages, excluded from the shares. Missing whole lines
can make two surviving lines appear adjacent. GC has no drawing-gap marks and the editor supplied
paragraph marks. Glen Claston's transcription uses a different alphabet, but T442 learned its
conversion from ZL and IT2a. This checks sensitivity to a different reading of the same pages.

## Secondary comparison

As in [T635](../t635/README.md), unequal adjacent openings are associated within paragraphs.
Pairs of gallows initials are scarce in A. In B they occur slightly more often than expected.
These observations do not enter the opening-share verdict.

| Section | Unequal-initial MI z | Gallows observed / expected | Directed ratios above 1.3 |
|---|---:|---:|---:|
| A | +7.015 | 0.426 | 9 / 10 |
| B | +12.695 | 1.085 | 9 / 10 |

## Reproduction

From the voynich-log worktree with NumPy, standard checkout paths and T442's IVTFF cache, run

```sh
nice -n 10 python3 -I -B scripts/t637_openings.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t637/t637.md -
```

The full report matched in a fresh process. T442's cross-reference identities and T632's
published opening and comparison tables reproduced. The native-token pass matched the T632
reader on the rendered text. Both paths use T442's conversion and the same EVA glyph tokenizer.
The temporary rendered file is removed after use.

Run the Python command alone with one of `--mutate=opening`, `--mutate=identity` or
`--mutate=self`. Each deliberate error stopped its respective check before the GC measurements.
