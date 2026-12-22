# T713 · Rejoining GC splits narrows the difference in the ending link

**“Spacing alone” under the exploratory rule in A.** The GC−ZL difference was
larger on lines with differing word counts. The interaction interval excludes
zero. Rejoining GC's extra splits reduced the difference on those lines from
+0.0403 to +0.0099. Its interval then included zero. Adding the same splits to
ZL produced a similar residual.

Section B shows a different result. The interaction is positive, but a positive
residual remains after either edit. B is descriptive. Only A decides.

| Paired comparison | A (95% interval) | B (95% interval) |
|---|---|---|
| GC−ZL, counts agree | +0.0108 (−0.0113 to +0.0326) | +0.0031 (−0.0032 to +0.0093) |
| GC−ZL, counts differ | +0.0403 (+0.0209 to +0.0772) | +0.0241 (+0.0157 to +0.0354) |
| Interaction, differ minus agree | +0.0295 (+0.0064 to +0.0691) | +0.0210 (+0.0109 to +0.0331) |
| Rejoined GC−ZL, counts differ | +0.0099 (−0.0083 to +0.0405) | +0.0160 (+0.0087 to +0.0252) |
| GC−split ZL, counts differ | +0.0106 (−0.0045 to +0.0388) | +0.0148 (+0.0079 to +0.0221) |

[Frozen plan](plan.md) · [All estimates, audit and ending categories](tables.md)
· [Earlier exploratory result](../t709/README.md) · [Sources](../t442/sources.md)

![Paired GC minus ZL differences, interaction and separate boundary edits](t713.svg)

## Design

The outcome R is T369's ratio of excess information between neighboring endings
to excess information within words. T709 compared GC with ZL in two groups of
lines defined by word-count agreement across ZL, GC and IT. Equal counts do
not guarantee identical boundaries. This follow-up tests the difference
between those two GC−ZL contrasts directly.

Reproduce T709 using its original group-specific page sets. For the interaction
draw from their union in each section so that each sampled page has exactly the
same multiplicity in both groups and both readings. A page absent from one
group contributes no counts there. The bootstrap retains each page's T709
partner shuffles. Recalculate R from pooled counts in each draw, take the mean
over the same ten seeds and subtract within draws. The 95% intervals are
percentiles of 2,000 whole-page draws. Point estimates agree with T709.
The A intervals can change because T709 sampled each group's own page set.

## Exact edits

Fix the original groups and T709's common ending categories. On differing lines
where the full readable glyph strings match, find each span between shared
boundaries with one ZL word and two GC words. Join only that pair in GC. In a
separate run insert only the same split in ZL. Keep other boundaries and glyphs
unchanged. T369's usual near-copy exclusion applies anew to the edited words.
The estimates reflect the effect of each edit on the complete statistic,
including its within-word denominator and shuffled reference.

| Section | Edited lines | Splits | Change in GC (95% interval) | Change in ZL (95% interval) |
|---|---:|---:|---|---|
| A | 165 | 192 | −0.0304 (−0.0499 to −0.0167) | +0.0297 (+0.0154 to +0.0487) |
| B | 516 | 693 | −0.0081 (−0.0146 to −0.0025) | +0.0093 (+0.0047 to +0.0163) |

In A the leading part most often ends in the glyph o, in B in l. The trailing
part most often ends in y in both sections. The [full counts](tables.md#final-glyphs)
separate the last glyph from the [T709 ending category](tables.md#t709-ending-categories).
For the trailing part the most common category is y in both sections, followed
by iin in A and by edy and iin tied in B. EMPTY means there is no ending part.
OTHER pools infrequent parts outside the fixed list.

## Limits

This question was chosen after T709. An interval containing zero does not
establish equivalence. A's residual interval still permits a positive difference.
These edits leave glyph discrepancies, more complex divisions, mergers and
unreadable spans alone. The data cannot settle which reader marked the original
boundaries more accurately. The page intervals condition on the transcription,
selection rule and fixed ending categories.

## Verification and reproduction

The [audit](tables.md#boundary-audit) counts pages in each section and group.
No group was empty on any draw. The ZL-different and GC-different columns count
edited lines whose scoring tokens differ from their native alignment tokens.
Both counts were zero. Every edit preserved all glyphs and all unrelated cuts,
inverted exactly and used known word divisions. T709's complete tables matched
byte for byte before either edited statistic or the interaction was calculated.
A second process reproduced T713's full tables byte for byte.

Use the T709 cache and NumPy. Run from the worktree root.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t713_splits.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t713/tables.md -
nice -n 10 python3 -I -B scripts/t713_graph.py
```

Each deliberate fault caused a nonzero exit at the intended check.

| Option | Check |
|---|---|
| `--mutate=cut` | Invalid internal boundary |
| `--mutate=pair` | Mismatched interaction draws |
| `--mutate=zero` | Confidence interval touching zero |
| `--mutate=pages` | Projection of page counts onto each group's columns |
| `--mutate=tables` | Byte comparison of reproduced output |
