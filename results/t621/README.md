# T621 · No additional common line-end form clears the screen

Only m met the T375 line criterion. It again missed the drawing-gap criterion.
The plume is less frequent in line-final words given the rest of the word.
The excess of ch over its shuffled expectation clears the size threshold but misses
the required z. This test cannot establish that the scribe substituted ch for sh.

| Candidate | Centered line excess | Line z | Gap z | Verdict |
|---|---:|---:|---:|---|
| m | +14.06 points | 34.85 | 2.40 | Line only |
| ch at a plume slot | +9.55 points | 4.56 | 2.18 | Below screen |
| @175; | +0.09 points | 2.68 | −0.13 | Below screen |
| @243; | — | — | — | No eligible words |

## Correction to F401 and the T383c note

The [earlier description](../t383/t383c.md) combines two different counts.
Five of the six words ending in @175; end a line. Only two have a literal aii immediately
before that sign. Both are on f86v3 and both allow m as the alternate reading.
The other line-final words end in iii or ai before the sign.
The reader takes the first reading of each alternative, so the secondary @175; on f52r
does not enter the count. See the [page and word audit](t621.md#numeric-code-audit-before-the-length-filter).

All three @243; occurrences are standalone, two at line ends. T374 excludes one-glyph words
because the test needs a nonempty word head. Neither rare code has enough observations
to establish absence of a positional preference. The plants test common changes only.

## Checks and limits

The reader with numeric codes turned off matched T328 exactly. A miniature tested both
codes, a drawing gap and a paragraph ending. Shuffled marks stayed below the screen,
all planted forms passed, and omitting the plants stopped scoring. The test uses
T375's centering and the [fixed cutoffs](plan.md). Its z values measure distance in
shuffle standard deviations. The plume unit is a slot. Two slots can belong to one word.
The gap test has fewer observations. The m estimate need not match the original T375
table exactly because keeping numeric glyphs changes the alphabet, the smoothing
and some word positions. See [all counts and controls](t621.md).

## Reproduce

Run from the voynich-log worktree with the standard checkout locations.

```sh
nice -n 10 python3 -I -B scripts/t621_forms.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t621/t621.md -
```

Append `--mutate=no-plant` to the Python command alone to reproduce the failed plant check.
