# T990 plan · independent recount of T962's short-identifier census

Fixed before any count is compared. Sources: the rule on #593, `results/t962/README.md`
and the rule on #565. T962's scripts are not read until after the recount.

## Inputs

- Files: `dl/ivtff/{ZL3b,IT2a,GC2a,FG2a,CD2a}-n.txt` (checkout `voynich-log`).
- Annex: `voynich_research/voynich_20261028/data/IVTFF_format.txt`, section "Annex 1: List of pages in the MS".
- Python 3.10 standard library, `python3 -I -B`, one process, below-normal priority, no randomness.

## Conventions (frozen defaults)

1. Comment lines (`#...`) and blank lines are skipped. Continuation lines starting with `/` are not loci.
2. Page header: a line `^<NAME>\s*<!...>` where NAME has no `.`, `,`, `;`. Variables come from `\$([A-Z])=(\S+)`.
   A header replaces all state of the previous page. `$Q`/`$P` are used literally.
3. Locus: any other line starting with `<`, matched by `^<NAME\.(\d+)(;([A-Za-z0-9]))?(,[^>]*)?>`.
   A line starting with `<` that fits neither pattern is a failing case.
4. Record = (page NAME, int(num), transcriber or none). Locator and type are ignored.
   A locus whose NAME differs from the active header's NAME, or that appears before any header, is a header mismatch.
5. Encode: `Q + P + zero-padded 3-digit num` (+ `;T` when a transcriber is present). num above 999 is unencodable.
6. Annex: rows `quire page Q P (Y|NO)` between "Annex 1" and the end. Page-break numbers and wrapped comment lines are ignored.
   Decode map: code `QP` -> page, from rows marked Y only. A code that maps to two Y pages makes the Annex ambiguous.
7. Pass per record: encode succeeds, header (Q,P) equals the Annex row for the page and that row is Y,
   decode(code) returns exactly (page, num, transcriber).
8. Collision within a file: one short key from two different records. A record printed twice with the same address is counted
   as a repeat, not a collision. Collision across files: one short key from two different (page, num, transcriber).
9. Pages with loci: distinct page names with at least one locus. Printed loci: all locus lines.
10. Foldout loci: pages whose name has a panel number after the side, regex `^f\d+[rv]\d+$`. fRos is counted apart and not in foldouts.
11. Unique addresses: distinct (page, num, transcriber) over the union of the five files.
12. Outside ZL3b: addresses printed by another file and absent from ZL3b.

## Reference to compare (T962 README table)

| File | Pages | Loci | Foldout | fRos |
|---|---:|---:|---:|---:|
| ZL3b | 227 | 5,385 | 1,066 | 160 |
| IT2a | 225 | 5,215 | 1,062 | 0 |
| GC2a | 226 | 5,367 | 1,065 | 148 |
| FG2a | 202 | 4,060 | 388 | 0 |
| CD2a | 131 | 2,196 | 0 | 0 |
| All | 227 distinct | 22,223 | 3,581 | 308 |

Also: 5,386 unique addresses; one outside ZL3b (`f89v2.26`, in IT2a and GC2a); zero collisions, missing codes,
header mismatches, forbidden destinations, unresolved lookups, wrong destinations; Annex 227 Y rows and 30 NO rows.

## Gate (before the comparison)

- Annex parses to 257 rows; Y codes are unique and Y page names are unique; anchors f1r=AA, fRos=ND, f116v=TX.
- Toy fixtures: suffix kept apart, zero padding, dropped leading zero detected, skipped numbers, panel versus placeholder,
  absent header, stale page state, collision within and across files, ambiguous Annex.
- A header with `$P` shifted by one must produce a wrong destination (mutation exits nonzero).

## Verdict rule

supported: every count above reproduces exactly under conventions 1-12. refuted: one fails with a concrete case.
undecided: a check cannot run. A convention fitted after a failed first run is listed as fitted in the README,
with the plan-default run kept in `plan_default/`.

## Outputs

`scripts/t990_recount.py`, `results/t990/{checks.csv,score.csv,unstated.csv,README.md}`. Two runs byte-identical.
