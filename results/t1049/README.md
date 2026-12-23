# T1049 · Does an independent recount reproduce T786's hand and language tag agreement?

**Verdict: supported.** Every count tested reproduces exactly from the raw page headers. The
[plan](plan.md) was written before any count. The 8 sources hash-matched and all controls passed
([controls.txt](controls.txt)) before scoring. Two runs were byte-identical.

The recount is stdlib only (`scripts/t1049_recount.py`) and reads page header lines alone. The
reviewed code was opened only after the numbers were in. No check failed, so
[checks.csv](checks.csv) has no failing file:line. Per-panel tags with their line numbers are in
[panels.csv](panels.csv).

## Results

| Claim | Source | T786 | Recount |
|---|---|---|---|
| L same / switched | ZL2b | 197 / 0 | 197 / 0 |
| L same / switched | ZL3a | 197 / 0 | 197 / 0 |
| L same / switched | IT2a | 196 / 0 | 196 / 0 (fRos has no header) |
| H same / switched / unavailable | ZL2b | 226 / 0 / 0 | 226 / 0 / 0 |
| H same / switched / unavailable | ZL3a | 226 / 0 / 0 | 226 / 0 / 0 |
| H same / switched / unavailable | IT2a | 224 / 0 / 2 | 224 / 0 / 2 (f116v, fRos) |
| L same / switched | CD2a | 131 / 0 | 131 / 0 |
| CD2a assigned L lacking | CD2a | 66 | 66 |
| Raw H same / switched / unavailable | ZL1b | 126 / 26 / 74 | 126 / 26 / 74 |
| Raw H same / switched / unavailable | ZL1c | 126 / 26 / 74 | 126 / 26 / 74 |
| Raw H same / switched / unavailable | ZL1r | 126 / 26 / 74 | 126 / 26 / 74 |
| ZL3b panels without A/B | ZL3b | 30 | 30 |
| ZL3b headers, assigned L, assigned H | ZL3b | 227, 197, 226 | 227, 197, 226 |
| ZL3b unassigned H | ZL3b | f115r (@) | f115r (@) |

Each of 1b, 1c and 1r was counted on its own, and the same 26 panels switch in all three (X3).
ZL2b and ZL3a were counted separately too. No edition has a duplicate header.

The 74 unavailable early hands split by cause:

| Edition | No $H tag | H=0 | H=X | H=Y |
|---|---:|---:|---:|---:|
| ZL1b | 66 | 0 | 6 | 2 |
| ZL1c | 66 | 0 | 6 | 2 |
| ZL1r | 0 | 66 | 6 | 2 |

CD2a-n carries no assigned L on a panel where ZL3b lacks A/B (X2: 0). The 30 ZL3b panels without A/B
are f57v, f65r, f65v, every f67 to f72 panel, f73r, f73v and f116v.

## Unstated steps

The plan names none of the glyph or markup steps in the task note, because it reads headers only.
Those steps (glyph units, apostrophes, `[a:b]`, `{..}`, commas, `<->`, `<~>`) are not used here. The
header-level steps below were unstated.

| Step | Plan | Reviewed code | Mine | Effect on counts |
|---|---|---|---|---|
| Header line | none | `<(f\w+)>\s+<!(.*)>` | `^<([^>.,\s]+)>\s+<!(.*)$` | None. Same panels and tags in all 8 files (X4) |
| Tag token | none | `\$(\w)=([^\s>]+)` | `\$([A-Za-z])=([^\s>]+)` | None |
| Repeated header | "duplicate pages" | aborts | reported, first kept | None, there are none |
| Assigned H, L | 1 to 5, A or B | same | same | None |
| Early edition with no `$H` tag | "absent" is coverage loss | same | same | Counted as unavailable, 66 in 1b and 1c |
| 1r H=0 | "1r's zero as missing" in README | not in the plan | 0 unassigned | 66 in 1r |
| fRos | none | ordinary ID | ordinary ID | The one missing L and H in IT2a |
| Row grouping 1b/1c, 2b/3a | none | grouped in README | each counted | Members equal, so the grouped row holds |

The README row for ZL1b/1c/1r mixes three causes of "unavailable" (absent tag, 0, X or Y). That is
a wording gap, not a count error.

## Limits

* The rule on #389 was not read. There is no network credential here, so T786's plan.md stood in for it.
* The I and Q columns, the illustration table, the paragraph-sample table, the early-H equals modern-C
  claim and the flag tables were out of scope.
* T786's own agreement is only as independent as the shared IVTFF header. CD2a's L tags are
  conversions of the same metadata, so agreement there shows that the conversion preserved it.
  It does not show that Currier judged the same pages.
* The count of switched hands (26) depends on raw numeric comparison of early H with ZL3b H. T786
  argues the early H is Davis-incompatible. This recount tested the count, not that interpretation.
* Everything is an exact integer count. No Monte Carlo is involved.

## Reproduce

```sh
cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w652/scripts/t1049_recount.py . ~/w652/dl/bible ~/w652/scripts ~/w652/dl OUT
```

Needs `dl/ivtff/{ZL3b-n,IT2a-n,CD2a-n}.txt` and `dl/t1049_zl/` (see [sources.md](sources.md)).
X4 is exploratory: it was added after reading the reviewed code.
