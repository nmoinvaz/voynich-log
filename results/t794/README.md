# T794 · Paragraph boundaries across IVTFF editions

[Plan](plan.md) · [Sources](sources.csv) · [Per-finding counts](counts.csv) · [Flags above 5%](flagged.csv)

**Most adjacent pairs stay together. A changed boundary can still alter an entire paragraph
or the positions of many pairs inside it.** In T658's IT2a comparison, 45 of 3,311 ZL pairs
are lost while 62 of 712 original paragraphs change membership. An opening-pair count and
its within-paragraph comparison can therefore have different exposure to the markup.

## All P loci

These rows split at the page, an explicit start or the previous end. Role order is only,
first, last, second, middle. A two-line paragraph ends on a last line. Missing context
includes inserted neighbors. Lost and gained refer to links between lines adjacent in
both files. The [full table](summary.csv) gives the separate start, end and locator counts.

| Source | P lines | Role changes | Missing role context | Lost links | Gained links |
|---|---:|---:|---:|---:|---:|
| ZL1b | 4,130 | 78 | 0 | 4 | 25 |
| ZL1c | 4,130 | 42 | 0 | 2 | 14 |
| ZL1r | 4,130 | 71 | 0 | 2 | 25 |
| ZL2b, 3a each | 4,130 | 0 | 0 | 0 | 0 |
| IT2a | 4,118 | 139 | 15 | 46 | 12 |
| GC2a | 4,130 | 139 | 0 | 43 | 10 |
| FG2a | 3,962 | 134 | 213 | 44 | 12 |
| CD2a | 2,175 | 212 | 2,003 | 2 | 70 |

RF1b-e, RF1b-er and VT0e lack explicit paragraph markup. They contribute coverage only.
ZL1b marks ends but lacks `<%>`. Its preceding ends still support the role comparison.
Using T328's start selector mechanically would lose 479 of 712 heads on 1b. This is a
[separate stress test](stress.csv). Those absences never enter the flag numerator.
Shared IVTFF markup may reflect editorial choices common to several files.

## Frozen samples

Each entry gives changed units and missing units in separate columns. The rule flags known
changes strictly above 5% of the original count. No scores or fitted models were rerun.

| Unit | ZL3b | IT changed | IT missing | GC changed | GC missing |
|---|---:|---:|---:|---:|---:|
| T658 within-paragraph links | 3,311 | 45 | 2 | 41 | 0 |
| T658 whole paragraphs | 712 | 62 | 1 | 25 | 0 |
| T705 same-page breaks | 516 | 11 | 0 | 3 | 0 |
| T705 first two lines on pages with a break | 669 | 13 | 1 | 5 | 0 |
| T707 first above second | 711 | 13 | 1 | 4 | 0 |
| T707 second above third | 649 | 18 | 1 | 8 | 0 |
| T707 middle | 1,459 | 63 | 1 | 103 | 0 |
| T707 above last | 492 | 33 | 1 | 10 | 0 |
| T721 adjacent restarts | 452 | 1 | 0 | 1 | 0 |
| T760 adjacent known heads in A | 120 | 7 | 0 | 2 | 0 |
| T760 adjacent known heads in B | 393 | 30 | 1 | 17 | 0 |
| T770 second word above opener | 2,027 | 37 | 3 | 60 | 0 |
| T774 across a gallows head | 442 | 18 | 2 | 4 | 0 |
| T784 adjacent paragraph sizes | 251 | 41 | 0 | 12 | 0 |
| T784 hand 2 in B | 115 | 23 | 0 | 8 | 0 |

ZL1c and 1r each change 13 of the 251 T784 pairs, all in the hand 2 B cell.
Both change 22 of 393 known head links in B and membership of 15 of 292 section S
paragraphs. These are narrow threshold crossings. T760 requires both original heads
to remain consecutive. A new head between them changes the link even when both remain.

## How to read the files

[Lines](lines.csv) and [pairs](pairs.csv) use all P loci matched by panel and numeric
locus. Roles require matching local order up to two lines earlier and one later. Gained
links stay outside frozen within-paragraph denominators. A source-only adjacency can
also arise when an intervening line is absent. Full membership requires contiguous
original lines and matching bounding neighbors. For T784 both adjacent marked
paragraphs must keep their spans. For T775 the explicit head anchoring the line pair
must be retained.

The [unit keys](units.csv) and [sample counts](samples.csv) follow three readers.

* E uses explicit starts, ends and page breaks. The written A/B reader retains f84v.50.
* L adds `@` as a possible start. T328 drops f84v.50 because none of its words pass
  the filter. That reference omission is held fixed across sources.
* S uses starts including `@` and page breaks. T325.build ignores ends. This mode
  covers T658, T705 and T707. It has no comparison with 1b. T707 assigns the first
  two transitions before assigning a last transition.

The [inventory](inventory.csv) checks T763's paths and adds later producers through
F883. F884 was present at the snapshot and remains outside the registered list.
Of 190 findings with assigned rows, 130 have at least one flag across all readings.
Only 9 of 23 findings with direct input rows cross the bar on those rows. Most other
flags belong to broader screens. A screen counts the named upstream sample where
a fitted or filtered subset cannot be recovered. Panel and reference rows indicate
sensitivity of the underlying sample. A flag alone says nothing about a change in
a study's verdict.

## Reproduce

Use the result commit with its original ledger and the project Python environment.
Run from the repository root with the cached [T442](../t442/sources.md) and
[T748](../t748/sources.md) inputs.

```sh
export DATA="$HOME/Source/voynich-log/dl" REPO="$HOME/Source/voynich-research"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t794_paragraphs.py "$REPO" "$DATA/bible" scripts "$DATA"
```

The optional final arguments `split`, `cut` and `heads` each triggered the intended
failure. A clean rerun matched every generated CSV byte for byte.
