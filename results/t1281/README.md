# T1281 · How many plants does Herbal A hold?

**Undecided under [the fixed rule](plan.md).** The surviving page count
falls exactly two short of the target. The adjustment for the one
qualifying lost leaf reaches it. A count of individual drawings remains
incomplete. [Machine-readable totals](totals.csv#L2)

| Rule | Result | Source |
|---|---:|---|
| r1 · Surviving Herbal A pages | 95 | [Pages, lines 2–96](pages.csv#L2-L96), one ZL header per row |
| r2 · Individual drawings on those pages | Unknown | [f42r](pages.csv#L67) and [f87v](pages.csv#L88) account for 4 drawings. The other 93 rows say `unsettled`. |
| r3 · Pages including two sides for each qualifying loss | 97 | r1 plus [f12r and f12v](losses.csv#L2) |

[Pelling's 2019 post](https://ciphermysteries.com/2019/06/18/what-if-sergio-toresella-was-sort-of-right-all-along)
already allows for a missing leaf in the original total quoted in
[his 2025 post](https://ciphermysteries.com/2025/02/02/bryce-beasley-alchemical-herbals-and-voynich-herbal-a).
Adding the leaf to that estimate again would count it twice. His arithmetic
agrees with r3 if each page stands for one drawing. The two documented
double pages show why that assumption matters. Counting one drawing on
every unsettled page would also give 97, this time on surviving pages
alone. That illustration of the ambiguity is not an r2 measurement.

The known span is at least 2. Support requires r1 itself to equal 97.
Refutation requires a miss greater than 2 or a span greater than 6.
Neither refutation follows from the observations. This check cannot
establish the contents of a lost leaf or a connection to another herbal.

## What was counted

All references below use [voynich-research at 816e49d80f5451d258511b551060feb070ea9d41](https://github.com/nmoinvaz/voynich-research/tree/816e49d80f5451d258511b551060feb070ea9d41).
The CSV columns refer to one-based file lines, including headers.

| Page ledger rows | Quire | r1 |
|---|---|---:|
| 2–16 | A | 15 |
| 17–30 | B | 14 |
| 31–46 | C | 16 |
| 47–58 | D | 12 |
| 59–66 | E | 8 |
| 67–74 | F | 8 |
| 75–86 | G | 12 |
| 87–92 | O | 6 |
| 93–96 | Q | 4 |

- `zl_line` points to `voynich_20261028/data/ZL3b-n.txt`. The two tags
  are illustration H and Currier A. See `voynich_20261028/data/IVTFF_format.txt`
  lines 679–690. The four panels of f90 have distinct headers at lines
  5944, 5960, 5973 and 5991. The census counts each panel once.
- `split_line` points to `research/2026-12-12-initiales-masquees/resultats/01-inventaire/split.json`.
  Every selected quire and sheet agrees with the physical leaf map.
- `s90_line` points to `research/2026-12-14-manuscrits-apparentes/catalogues/yale.csv`.
  Its first 109 data rows match the early herbal pages across languages.
  Only 85 pass r1 there. Later pages lie outside that sample. See S90
  `PROTOCOLE.md` lines 13–15 and `BOTANIQUE.md` lines 26–28 and 61–64.
  S90's page comparisons do not enumerate individual plants.

## Drawing evidence

The P26 atlas file is missing (`sources/missing.csv` line 151).
`voynich_phase26/RAPPORT.md` lines 12 and 41 describe broad regions.
The surviving page records below explicitly enumerate two drawings each.
No complete page-by-page drawing census was available. No image was scored.

| Page | ZL header | Drawings | Evidence |
|---|---:|---:|---|
| f42r | 1768 | 2 | ZL editorial comment L1772, [quire 6 description](https://www.voynich.nu/q06/index.html#f42r) |
| f87v | 5662 | 2 | Catalogue L39, [quire 15 description](https://www.voynich.nu/q15/index.html#f87v) |

Catalogue refers to `research/2026-11-18-renvois-entre-plantes/catalogue/RAPPORT.md`.
Line 39 describes shared structures on f23r, which stays unsettled.
The other double examples there, f40v, f43v and f48v, carry Currier B
at ZL lines 1701, 1852 and 2071.

## Missing leaves

[Every missing leaf](losses.csv) has a ZL notice and a line in
`research/2026-12-15-reclames/collation.csv`. Only f12 falls inside
a gathering with a surviving Herbal A page. ZL records its stub. The
opposite leaf f13 belongs to B4 (ZL L526, split L55, S90 catalogue L23).

| Lost leaves | Quire | ZL line | Collation line | Added sides | Reason |
|---|---|---:|---:|---:|---|
| f12 | B | 523 | 3 | 2 | Internal loss |
| f59–64 | H | 2646 | 9 | 0 | No qualifying page |
| f74 | L | 3973 | 13 | 0 | No qualifying page |
| f91–92 | P | 6012 | 17 | 0 | Entire gathering absent |
| f97–98 | R | 6229 | 19 | 0 | Entire gathering absent |
| f109–110 | T | 7624 | 21 | 0 | No qualifying page |

Quire H is the easy mistake. Both f58 sides carry A but have marginal
stars (ZL L2535, L2592). Both f65 sides carry H without a Currier tag
(L2649, L2658). Neither pair satisfies both conditions on the same page.

## Checks

The [script](../../scripts/t1281_count.py) runs the fixtures in the
[plan](plan.md) before each count. It checks the pinned ZL digest, both
copies, the sheet map, all early S90 herbal pages and the missing-leaf
list against the surviving folio numbers. Both serial runs and all file
comparisons exited 0. Plan commit `c7b3051f` preceded the census.

```sh
set -e
scratch=$(mktemp -d)
for run in a b; do
    nice -n 10 python3 -I -B scripts/t1281_count.py ~/Source/voynich-research ~/Source/voynich-log/dl "$scratch/$run"
done
diff -r "$scratch/a" "$scratch/b"
for file in pages.csv losses.csv totals.csv; do
    cmp "$scratch/a/$file" "$scratch/b/$file"
    cmp "$scratch/a/$file" "results/t1281/$file"
done
```
