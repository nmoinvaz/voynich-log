# T786 · Which page tags change across editions?

**Every shared A/B assignment agrees. Every shared Davis hand assignment agrees.**
None of the comparable substitutions crosses the [planned](plan.md) 5% threshold.
The apparent hand changes all come from using the same field name for two different systems.
Missing tags can still change which pages enter a study.

## Page audit

Counts refer to exact folio panels, including foldout panels. Each row gives counts per edition.
The denominators are assigned ZL3b headers. Blank or unassigned tags never count as switches.

| Source | L same / 197 | H same / 226 | H switched | H unavailable | I same / 227 | Q same / 227 |
|---|---:|---:|---:|---:|---:|---:|
| ZL1b, 1c (raw H) | 197 | 126 | 26 | 74 | 221 | 227 |
| ZL1r (raw H) | 197 | 126 | 26 | 74 | 222 | 227 |
| ZL2b, 3a | 197 | 226 | 0 | 0 | 227 | 227 |
| IT2a-n | 196 | 224 | 0 | 2 | 225 | 225 |
| CD2a-n (L only) | 131 | — | — | — | — | — |

ZL3b has 30 panels without A/B. The hand on f115r is marked @ and stays unassigned at page level.
IT2a lacks f116v and fRos. CD2a lacks 66 assigned language tags. Its shared IVTFF metadata agrees with
the T742 loader but cannot establish an independent judgment by Currier. On the ZL3b paragraph sample
the missing CD2a coverage amounts to the following.

| Unit | Reference with L | Missing CD2a L | Switched |
|---|---:|---:|---:|
| Pages | 196 | 65 | 0 |
| Lines | 4,023 | 1,810 | 0 |
| Words | 34,190 | 17,303 | 0 |

Illustration tags differ on the following panels. These differences are outside the hand and language flag rule.

| Panels | ZL3b I | Earlier I | Editions |
|---|---|---|---|
| f58r, f58v | S | T | 1b, 1c, 1r |
| f76r | T | B | 1b, 1c, 1r |
| f86v5, f86v6 | T | C | 1b, 1c, 1r |
| f116v | T | S | 1b, 1c |

[Sources and hashes](sources.csv) · [Raw headers and comparisons](pages.csv) ·
[Agreement by panel](agreement.csv) · [Tag totals](tags.csv)

## Why the early hand IDs differ

The archive's `voynich_20261028/data/000_README.txt` documents modern H as Davis and C as the old
Currier hand. **Every early H matches modern C** across all panels after reading 1r's zero as missing.
See the [schema check](schema.csv). The [registered flags](registered_flags.csv) keep 1r in its planned
place. As agreed on [#389](https://github.com/nmoinvaz/voynich-log/issues/389), the interpretation
groups it with 1b and 1c. Only 2b onward and IT2a share the modern H convention here.

If the early numeric IDs were used as Davis IDs, 25 of 195 paragraph pages with both assignments
would change cell and 44 would lose coverage. All three substitutions give the same [raw flags](flagged.md).
The [comparable list](comparable_flags.csv) has no entries.

| Scope above 5% under each raw substitution | Distinct findings |
|---|---:|
| Recoverable input | 23 |
| Broader input screen | 26 |
| Secondary comparison | 8 |
| Control | 2 |
| Total | 59 |

These flags measure exposure to using the wrong field. They do not establish that any finding
used the wrong field or that its conclusion would change. A finding may have several unit rows.
T784 had no finding at the snapshot and is separate.

| Selected inputs under each early H substitution | Units | Switched | Lost coverage |
|---|---:|---:|---:|
| T668, T685, T701 later lines | 3,279 | 361 | 1,058 |
| T689, T690, T718 words | 33,731 | 3,481 | 13,828 |
| T689, T690, T718 junctions | 29,753 | 3,056 | 12,439 |
| T712 later lines | 2,997 | 293 | 868 |
| T784 adjacent paragraph pairs outside quire T | 254 | 39 | 37 |

## Reading the audit

The [inventory](inventory.csv) joins T763's producer list to the ledger through F876 and searches
task prefixes for additional scripts. [Counts](counts.csv) give each source and unit. A known switch
on either selected axis counts once. Otherwise an unavailable assignment is coverage loss. The flag
uses original units, with the comparable-only share beside it. CD2a contributes L alone.
See [all flag rows](flagged.csv), [page weights](weights.csv) and [weights by axis](weights_by_tag.csv).

Units stay on their ZL3b pages. No study statistic was rerun. An input row counts the recoverable
physical sample. A screen uses a parent sample where the final filters or fitted selections cannot be
recovered directly. Its nonzero share need not transfer to the final subset. Language screens use
wording in the ledger and task rules. Inventory-only rows keep other findings visible without claiming
they stratify. F745 and F761 have separate hand maps, so only L is tested for them.
[Position counts](positions.csv) check original T763 units against its archived totals and give
additional L coverage for within-page positions. Cross-page pairings are outside that table.

## Reproduce

Run from the root of this result commit with the ledger frozen at 85bee8b6. Later ledgers deliberately
fail the snapshot check. Use the cached [ZL editions](../t748/sources.md) and [IVTFF files](../t442/sources.md).
Set DATA to the download directory and REPO to the local research archive.

```sh
export DATA="$HOME/Source/voynich-log/dl" REPO="$HOME/Source/voynich-research"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t786_findings.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Each optional final argument `duplicate`, `weight`, `schema` or `inventory` injects one fault.
All four failed at their intended checks. A clean run regenerated every table byte for byte.
