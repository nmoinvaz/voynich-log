# T714 · The GC ending difference persists on lines with identical glyphs

**Mixed** under the [exploratory rule](plan.md). In section B, when the
readers disagree on word count, GC has a higher ending-link ratio than ZL
in both groups. The paired interval for the gap between groups spans zero.
The excess survives even when all glyphs match and T713's exact splits
are rejoined. The remaining mergers and more complex divisions can still
change the ratio. The result does not identify which reading is more accurate
or how much of the gap comes from spacing.

| Section B, differing counts | Lines | GC minus ZL | 95% paired interval |
|---|---:|---:|---:|
| Identical glyphs | 719 | +0.0169 | +0.0084 to +0.0282 |
| Other lines | 637 | +0.0205 | +0.0075 to +0.0391 |
| Other minus identical | | +0.0037 | −0.0146 to +0.0254 |
| Other, readable only | 415 | +0.0206 | +0.0019 to +0.0461 |
| Readable differences minus identical | | +0.0037 | −0.0197 to +0.0314 |

On B lines with agreeing counts, both intervals include zero. In A the
gap on differing counts is sensitive to unreadable text. Omitting those
lines moves the point estimate toward zero and widens the interval.

| Section A, differing counts | Other minus identical | 95% paired interval |
|---|---:|---:|
| All lines | +0.0564 | +0.0032 to +0.1171 |
| Readable only | +0.0062 | −0.0773 to +0.1043 |

The most frequent final-glyph disagreements in B on readable lines with differing
counts are reciprocal. These counts alone cannot assign the difference in
R to specific substitutions.

| ZL final | GC final | Aligned changes |
|---|---|---:|
| r | s | 15 |
| s | r | 15 |
| y | o | 8 |
| Other pairs | | 28 |
| Total changes | | 66 |

[Preregistered comparison](plan.md) · [Ratios, line counts and substitutions](tables.md)
· [T713 boundary edits](../t713/README.md) · [Original T709 grouping](../t709/README.md)

![Paired intervals by count agreement, section and glyph group](t714.svg)

## Groups and estimates

Count agreement is across ZL, IT and GC as in T709. Glyph agreement compares
only ZL and GC. The identical group requires fully readable, identical atomic
glyph strings after removing all boundaries. The other group contains every
remaining line, including unreadable text. The confirmed differences row
excludes those unreadable cases as a sensitivity check. The inventory includes
lines with no usable scoring tokens. This accounts for the small differences
between inventory and contributing lines in the count-agreeing groups.

On count-differing lines, keep T713's GC rejoins. These change only lines
with identical glyphs. All other lines retain their original boundaries.
Count-agreeing lines keep their original text too. Within each group, recompute
T369's ratio R with T709's shared ending categories and ten seeds. R divides
excess information between neighboring endings by excess information within words.
Changing the group changes both terms and their shuffled references. A full-sample
ratio need not equal a weighted average of the group ratios.

Use T713's same 2,000 whole-page draws for both readings and every group in a
section. Subtract within each draw for GC minus ZL and for the difference of
these contrasts. The 95% intervals are percentile intervals conditional on the
original readings, grouping, ending categories and within-page partner shuffles.
They do not include uncertainty in editorial decisions. The readers share
pages and the GC conversion used ZL and IT as references.

## Final glyph comparison

For each readable mismatch, align the unspaced sequences with unit costs for
insertions, deletions and substitutions. For each ZL word-final glyph, consider
every partner possible on a minimum-cost path. A change requires a unique GC
position across those paths and a word ending at that position in GC too.
The [audit](tables.md#zl-word-final-alignment) counts nonfinal partners,
deletions and ambiguous positions separately. Each row of the
[substitution table](tables.md#changed-final-glyphs) counts positions,
so one line may contribute several. A discrepancy is directional from ZL to GC.
It does not identify an error in either transcription.

## Controls and reproduction

The [T709](../t709/tables.md) and [T713](../t713/tables.md) reports reproduced
byte for byte before group ratios were measured. All counts matched, every
T713 edit inverted exactly and all page draws contained contributing lines.

An initial toy example had an extra optimal path, because deleting the intended
substitution and changing its neighbor had the same cost. The fixture now
requires that tie and also checks a distinct unambiguous substitution. An initial
run stopped before any new ratio because the empty-draw check lacked an import.
The import was restored and the controls rerun without changing the rule.

A fresh run reproduced the T714 tables byte for byte. Each deliberate fault
exited nonzero at its intended check.

| Option | Check |
|---|---|
| `--mutate=tie` | Competing optimal paths |
| `--mutate=end` | Word-final partner |
| `--mutate=tables` | Exact output comparison |
| `--mutate=glyph` | Identical glyph sequences with different boundaries |
| `--mutate=order` | Order of selected lines |
| `--mutate=zero` | Interval touching zero |

Run from the worktree root with the T713 data and NumPy.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t714_glyphs.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t714/tables.md -
nice -n 10 python3 -I -B scripts/t714_graph.py
```
