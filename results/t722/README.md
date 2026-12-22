# T722 · Complex divisions carry the remaining GC difference in B

**Complex spans** meet the [exploratory rule](plan.md). After the exact GC
splits from T713 were rejoined, restoring ZL's cuts only in complex spans
reduced B's GC minus ZL difference by 0.0139. The remaining interval included
zero. Restoring merges alone or shifts alone left a positive interval.

| Cuts restored in rejoined GC | B difference (95% paired interval) | A difference (95% paired interval) |
|---|---|---|
| None | +0.0169 (+0.0084 to +0.0282) | −0.0072 (−0.0357 to +0.0281) |
| Merges only | +0.0144 (+0.0071 to +0.0239) | +0.0044 (−0.0078 to +0.0177) |
| Shifts only | +0.0155 (+0.0071 to +0.0266) | −0.0073 (−0.0357 to +0.0280) |
| Complex only | +0.0030 (−0.0012 to +0.0097) | −0.0155 (−0.0414 to +0.0191) |
| All | 0 exactly | 0 exactly |

The paired change in B under the complex edit was −0.0139 (−0.0238 to
−0.0056). Only B decides. All single-class intervals for the remaining
difference include zero in A.

![GC minus ZL intervals in B and A for separate boundary edits](t722.svg)

[All differences, changes and overlaps](tables.md) · [Zero control](control.md)
· [Complex span counts](complex.md) · [T714 sample](../t714/README.md)

## What changed

Keep the lines on which word counts differ across ZL, GC and IT but readable
glyphs match between ZL and GC. Rejoin the GC pairs specified in T713 first.
Count one event between consecutive shared boundaries when the two readers
differ inside that span. A merge is two words in ZL and one in GC. A shift
keeps the word count but moves the internal cuts. All remaining differences
are complex. For each class, restore ZL's cuts in all such spans starting
from the same rejoined GC reading. Preserve every glyph and all other cuts.

| Section | Class | Events scored | Lines | Pages |
|---|---|---:|---:|---:|
| B | Merge | 61 | 59 | 36 |
| B | Shift | 2 | 2 | 2 |
| B | Complex | 68 | 64 | 27 |
| A | Merge | 102 | 100 | 60 |
| A | Shift | 1 | 1 | 1 |
| A | Complex | 19 | 19 | 17 |

Most complex spans in B are a single ZL word divided into three GC words.
This [descriptive breakdown](complex.md) was added after the class comparison.
It does not test the effect of any subtype alone.

| ZL words | GC words | B events | A events |
|---:|---:|---:|---:|
| 1 | 3 | 65 | 10 |
| 1 | 4 | 2 | 1 |
| 3 | 1 | 1 | 8 |

The pre-score audit stopped on one ZL drawing gap in B. At f34r.5 the
native parser uses `<~>` as a boundary. The T369 scoring parser removes it.
As [recorded before the control](plan.md#pre-score-audit), use the actual
scoring cuts for every edit. The native count has one more merge and one
fewer shift. The [native recount](tables.md#boundary-events) checks that
difference. There were no glyph discrepancies.

## Interpretation

The previous [T714](../t714/tables.md) identical-glyph estimates reproduced
at published precision. Keep the fixed ending categories and recompute
T369's near-copy exclusion and within-page partner shuffles for each edited
reading. R divides excess information between neighboring endings by excess
information within words. Average over ten seeds and subtract within each
of T714's 2,000 shared page draws. The intervals are percentiles over page
resampling conditional on these readings, categories and shuffles.

Lines can carry several events, and R is a ratio. Changes from separate
edits need not add up. The complex interval includes zero and still allows
a positive residual. The rule does not show that every other class has
zero effect, that these readers are independent or that ZL is more accurate.

## Checks and reproduction

Full restoration rebuilt every ZL line from GC. The two readings were scored
separately. The [gate](control.md) required exact zero at unit weights and on
every paired draw in both sections. It passed and was committed before
computing the residuals. A fresh process reproduced the tables and the
descriptive inventory byte for byte. Each deliberate error exited nonzero.

| Option | Check |
|---|---|
| `--mutate=gap` | Position of the native drawing gap |
| `--mutate=edge` | Interval touching zero |
| `--mutate=draw` | Single nonzero draw |
| `--mutate=glyph` | Identical glyph stream |
| `--mutate=omit` | Restoring just the selected class |
| `--mutate=missed` | Remaining one-to-two split |

From the worktree root with T714's cache and NumPy, run

```sh
run_boundary_kinds() {
  OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t722_kinds.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_boundary_kinds --control | diff -u results/t722/control.md -
run_boundary_kinds | diff -u results/t722/tables.md -
run_boundary_kinds --describe | diff -u results/t722/complex.md -
nice -n 10 python3 -I -B scripts/t722_graph.py
```
