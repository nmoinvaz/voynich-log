# T990 · independent recount of T962's short-identifier census

**Supported under one fitted convention.** Every count in T962's README reproduces exactly:
22,223 printed loci, 5,386 unique addresses, 3,581 foldout loci, 308 fRos loci, 227 distinct pages,
one address outside ZL3b (`f89v2.26`, in IT2a and GC2a, short key `OI026`), and no collision,
missing code, header mismatch, forbidden destination, unresolved lookup or wrong destination.
The foldout definition was not stated in the plan. The plan default gave 3,447, so it is fitted (below).

| File | Pages | Loci | Foldout | fRos | Affected |
|---|---:|---:|---:|---:|---:|
| ZL3b | 227 | 5,385 | 1,066 | 160 | 0 |
| IT2a | 225 | 5,215 | 1,062 | 0 | 0 |
| GC2a | 226 | 5,367 | 1,065 | 148 | 0 |
| FG2a | 202 | 4,060 | 388 | 0 | 0 |
| CD2a | 131 | 2,196 | 0 | 0 | 0 |
| All | 227 | 22,223 | 3,581 | 308 | 0 |

Files: [checks.csv](checks.csv) (every check with value, expected, result; 0 FAIL),
[score.csv](score.csv), [failing_cases.csv](failing_cases.csv) (empty: no failing `file:line`),
[unstated.csv](unstated.csv), [plan.md](plan.md).

## Unstated-steps table

| Step | Source | Effect if changed |
|---|---|---|
| Comment, blank and `/` lines are not loci | mine | none |
| Page header is `<NAME>` then `<! ...>`; variables reset per header | mine | none |
| Locus is `<NAME.num[;T][,locator]>`, num as integer | mine | none; 0 unparsed lines |
| Address ignores locator and type | rule | unique addresses stay 5,386 with locator kept (locators agree across files) |
| **Foldout = panel-suffixed page name, plus parent pages the Annex names with "included in"** | **fitted to the reference numbers** | plan default (panel names only) gave 3,447; the 134 missing loci are f101r and f101v (38 in ZL3b, IT2a, GC2a; 20 in FG2a) |
| Foldout by folio group (reviewed code: folio of any NO or digit-suffixed Annex row) | reviewed code | same 3,581; equivalent on this data |
| fRos counted apart from foldouts | reviewed README | none |
| Pages with loci = distinct page names printing a locus | mine | none |
| Unique addresses = union of (page, int num, transcriber) | mine | none |
| A repeated address in one file is a repeat, not a collision | mine | none; 0 repeats |
| Annex rows by regex `quire page Q P Y/NO` after "Annex 1:" | mine | none; 257 rows, 227 Y, 30 NO |
| Transcriber suffix is `;X` after the number | mine | none; no real record has one, fixtures only |

The foldout rule is fixed by the reference numbers, not independent confirmation of it. The plan default run
is kept in [plan_default/](plan_default/) (5 FAIL rows, all foldout counts). The rest matched on the first run.

## How independent

The script `scripts/t990_recount.py` was written from the T962 README and the #565 rule only. I read
`scripts/t962_score.py` after the recount to take its foldout convention. It does not import or call any T962 code.
The Annex was parsed once, by regex. T962 used two parses; the row counts (227 Y, 30 NO) and anchors
(f1r AA, fRos ND, f116v TX) agree with its stated gate.

## Gate and controls

- Annex: 257 rows, 227 Y, 30 NO, no duplicate page rows, Y codes unique, anchors pass.
- 12 toy fixtures pass: suffix kept apart, zero padding, dropped leading zero, skipped numbers, panel versus
  placeholder, absent header, stale page state, collision within a file, repeat is not a collision, shifted `$P`,
  missing `$P`, ambiguous Annex.
- Mutation: a shifted `$P` on f1r gives 28 loci per file that fail ("header differs from Annex"), exit 1
  ([mutate/](mutate/)). The shift is caught at the header check, before decode.

## Replay

```sh
R="$HOME/Source/voynich-research"; D="$HOME/Source/voynich-log/dl"
python3 -I -B scripts/t990_recount.py "$R" "$D" results/t990
python3 -I -B scripts/t990_recount.py "$R" "$D" results/t990/plan_default --plan-default
python3 -I -B scripts/t990_recount.py "$R" "$D" results/t990/mutate --mutate   # exits 1
```

Two runs of the default replay were byte-identical (checks, score, unstated, failing cases). Runtime is seconds.
Suffix handling was exercised on fixtures only, as in T962. Repeated addresses across files do not imply the same reading.
