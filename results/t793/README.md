# T793 · Does the same gap mark fall at the same word?

[Plan](plan.md) · [Sources](sources.csv) · [All finding counts](counts.csv) · [Flags above 5%](flagged.csv)

IT2a marks a gap on 600 of 616 ZL3b paragraph lines with a drawing gap. Yet replacing
the marks changes the first restart's **word offset** in at least one member of many pairs.
A different offset can arise solely from earlier word division. No study score was recomputed.

## The first usable gap on both lines

Each row uses T721's fixed 452 adjacent pairs. Missing means that a P locus is absent.
A source with no paragraph gaps has no comparison. The flag uses all original pairs.

| Source | Same | Moved | Lost | Missing | Changed |
|---|---:|---:|---:|---:|---:|
| ZL1b, 1c each | 449 | 3 | 0 | 0 | 0.66% |
| ZL1r, 2b, 3a each | 451 | 1 | 0 | 0 | 0.22% |
| IT2a | 303 | 137 | 12 | 0 | 32.96% |
| CD2a | 80 | 89 | 209 | 74 | 65.93% |
| RF1b-e, RF1b-er each | 312 | 138 | 2 | 0 | 30.97% |
| FG2a, GC2a, VT0e each | — | — | — | 452 | — |

Only T736's pharmaceutical cell crosses 5% in earlier ZL. A single changed pair
out of twelve is enough. Its offset differs on f89r1.9. The other early ZL change
at f42v.2 occurs in 1b and 1c. RF draws on GC and ZL. Files sharing the IVTFF
editorial layer need not give independent evidence about page layout.

## Where the IT2a changes come from

A spacing-only move requires identical native glyph streams and a cut at the same
glyph offset on **every moved member**. Different index means at least one moved
cut changes numeric glyph offset. Uncertain means all moved cuts keep that index
but at least one glyph stream differs. Neither category establishes physical
movement on the manuscript. A missing required gap or violated no-gap condition
takes precedence over moves. All three kinds of move still count.

| Frozen unit | Original | Spacing only | Different index | Uncertain | Lost | Changed |
|---|---:|---:|---:|---:|---:|---:|
| All literal P marks | 746 | 51 | 21 | 38 | 23 | 133 |
| T328 junctions | 732 | 51 | 20 | 38 | 23 | 132 |
| T721, T724, T736 pairs | 452 | 71 | 17 | 49 | 12 | 149 |
| T730 unsplit upper | 47 | 0 | 2 | 7 | 6 | 15 |
| T732 mapped to GC | 172 | 19 | 6 | 12 | 5 | 42 |
| T732 mapped to both GC and IT | 120 | 0 | 4 | 0 | 0 | 4 |
| T738 first | 357 | 22 | 9 | 19 | 5 | 55 |
| T738 last | 583 | 45 | 10 | 34 | 19 | 108 |
| T772 upper restart | 569 | 46 | 15 | 37 | 13 | 111 |
| T778 ch/sh restart | 181 | 12 | 3 | 8 | 5 | 28 |

T732's three-reading subset requires matching token counts, so its low change
rate is conditional on that filter. The glyph test is conservative. It cannot
certify the same cut across unrelated alphabets. An unchanged word offset can
also hide a change in the underlying glyphs.

## Audit trail

[Every mark](marks.csv) includes non-P loci and edge marks. The [per-line table](lines.csv)
matches numeric P loci on the same folio panel. [Alignment](alignment.csv) and
[totals](summary.csv) give the literal and combined readings. Offsets count slots or
glyphs to the left. Both punctuation separators count. T442's alternate readings
use their first branch. Exact offsets match first, then ordered remaining markers.
Source-only and extra marks stay outside the frozen denominator.

The [producer inventory](inventory.csv) checks T763 against the frozen ledger through
F883. [Unit keys](units.csv) give requirements and [samples](samples.csv) give totals.
The 733 positions in T763 include one gained with numeric codes. Original T328
keeps 732. For first usable gaps the reference readable slots remain fixed, including
collapsing successive marks across an unreadable token. T738 merges unreadable
outer pieces, as on f2r.4. T772 uses the written loader and needs the lower locus
but no lower mark. T778 counts candidate words before matched-stratum filtering.
For ordinary junctions and internal controls a newly inserted gap can remove a unit.

Inputs count the indicated gap dependency. Screens cover parent populations where
the full downstream filters or fitted keys were unavailable. A clean-line screen
uses T434's P0/P1 inputs. Panel and reference rows measure exposure in the underlying
gap sample. We do not count scripts that merely treat a gap as punctuation as
restart studies. Across all sources 37 distinct findings have at least one flag
among 61 traced findings, including screens and secondary uses. No flag by itself
implies a change in a finding's conclusion.

## Reproduce

Use this result commit, its original ledger, the project Python environment and the
cached [T442](../t442/sources.md) and [T748](../t748/sources.md) inputs. From the root run

```sh
export DATA="$HOME/Source/voynich-log/dl" REPO="$HOME/Source/voynich-research"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t793_gaps.py "$REPO" "$DATA/bible" scripts "$DATA"
```

The optional final arguments `first`, `cut` and `junction` each triggered the
intended failure. The clean rerun matched every generated CSV byte for byte.
