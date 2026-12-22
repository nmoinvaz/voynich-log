# T832 · Do the same P-line numbers identify the same text?

[Issue 435](https://github.com/nmoinvaz/voynich-log/issues/435) · [Plan](plan.md) ·
[Audit](audit.csv) · [Line distances](distances.csv) · [Exclusions](excluded.csv)

**Supported.** Every eligible ZL3b line had a unique closest match on its page,
and that match carried its own line number. Neither comparison produced a
[flag](flags.csv) or a reciprocal swap. Both met the 1% limit.

| Comparison with ZL3b | Union of IDs | Missing | Duplicate | Short | Eligible | Flags |
|---|---:|---:|---:|---:|---:|---:|
| IT2a | 4,024 | 1 | 0 | 164 | 3,859 | 0 |
| GC2a | 4,024 | 0 | 0 | 166 | 3,858 | 0 |

The missing IT2a ID is f106r.29. Every eligible ID had at least two candidates
on each side. The comparison covers A/B pages and lines at least 15 glyph
units long in both readings. It cannot establish physical identity from
images, detect a mistake shared by the files or settle short lines. Matching
numbers can still cover different readings of individual words.

## Earlier samples

| Original sample | Original lines | Eligible against IT2a | Eligible against GC2a | Flags in either |
|---|---:|---:|---:|---:|
| T653 retained | 1,876 | 1,774 | 1,774 | 0 |
| T654 outside T653 | 2,148 | 2,085 | 2,084 | 0 |
| Of those, readable ends | 1,905 | 1,851 | 1,850 | 0 |

[Exposure by comparison and section](exposure.csv) uses the original line
counts and readability rules. No readings were reassigned and no earlier
agreement scores were recomputed.

## Method and controls

Use the [T653 selection](selection.csv), T442 reader, T637 pooled GC conversion
and T632 EVA glyphs. Remove separators before splitting letter runs into
glyphs. Keep nonletter codes atomic. For every eligible pair on a page,
divide the unit-cost edit distance by the longer glyph length. A flag
requires a different number, a unique reciprocal nearest match at most
.10 away, a margin of at least .15 in each direction and a nominal distance
of at least .30. All comparisons use exact fractions. The displayed
distances are rounded.

The [toy](toy.csv) checks ambiguous matches, a swap, a missing line, a short
line, duplicates, threshold equality and atomic codes. The bit-parallel edit
routine agreed with T383's dynamic program on 100 generated string pairs.
The deliberate mutation failed on the known swap.

| Reading | IDs swapped per trial | Exact recoveries, minimum–maximum | Joint passes | Noise-only passes |
|---|---:|---:|---:|---:|
| ZL3b | 194 | 185–193 | 20/20 | 20/20 |
| IT2a | 192 | 182–191 | 20/20 | 20/20 |
| GC2a | 192 | 185–190 | 20/20 | 20/20 |

Trial zero in [the control records](trials.csv) checks self-identity. Each
other trial substitutes 3% of glyph units in a copy and scores both the
copy and a disjoint set of adjacent ID swaps applied to that copy.
The swaps permute columns of the same distance matrix. No unchanged ID
was falsely flagged. The [gate](gate.csv) passed in all readings and was
committed at `853954ce` before the comparison. The joint criterion required
90% exact recovery and at most 1% false flags on unchanged IDs. Both the
joint and noise-only controls required at least 18 passes in 20 trials.

A second implementation checked the reciprocal inequalities directly.
All 7,717 nominal distances also matched the dynamic program. The two
methods share the tokenization. All CSV outputs replayed byte for byte.

## Reproduction

From the worktree root with the original [files](sources.csv) and NumPy installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t832_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t832_audit.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

Omit `--verify` to write the tables. For a deliberately failing fixture
replace it with `--mutate=swap` on the gate command.
