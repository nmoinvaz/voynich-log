# T797: do the restart results hold when IT2a's own gap marks pick the restarts?

Call: **the premise does not hold; nothing to rerun.** The IT2a arm of T721, T724, T772 and T778 already took its gaps from IT2a's own `<->` marks. The rule says to skip any producer that did, so no gate or score was run. The logged IT2a values stand.

## Gap source of each IT2a arm

| Producer | Finding | IT2a unit builder | Reads | Logged units ZL3b / IT2a |
|---|---|---|---|---|
| `t721_post.py` | F811 | `reading_rows` -> `lines(dl/ivtff/IT2a-n.txt)` -> `t343_stem_columns.pairs` | IT2a's own flags | 452 / 465 |
| `t724_partners.py` | F814 | `load` -> `lines(IT2a-n.txt)` -> `units`; checked equal to `T.reading_rows` | IT2a's own flags | 452 / 465 |
| `t772_restart.py` | F864 | `units(T.data(name))` -> `H.marked`, `W.loader("written")` on `IT2a-n.txt` | IT2a's own flags | 569 / 572 |
| `t778_restart.py` | F870 | `read` -> `lines(IT2a-n.txt)` -> `corpus` | IT2a's own flags | 181 / 190 |

`t343_stem_columns.pairs` takes the first flagged gap of each line of the file it is given. It is named for T343's ZL pairs, but it has no ZL gap list. ZL positions enter only the ZL3b arm. The IT2a unit sets already differ from the ZL3b ones, in count and in members.

## Against T793's alignment (`source.json`)

| Check | Count |
|---|---|
| Paragraph lines the loader reads | 4023 |
| Lines where the loader's first gap index equals T793's first literal IT2a gap | 4005 |
| Same gap, index differs by one (the loader drops unreadable `?` words, T793 counts them) | 18 |
| Loader has a gap T793 lacks, or the reverse | 0 |
| T793 lines outside paragraph lines (no producer reads them) | 10 |

T721 pairs, ZL3b against IT2a, by line pair: 419 in common, 33 ZL only, 46 IT2a only. Of the 419, 253 use the same word indexes in both lines and 318 the same two words.

T793's 149 changed of 452 counts how far IT2a moves ZL's frozen units. It does not describe the IT2a arm's units, which were never ZL's.

## Not run

* Gates and scores: skipped by the rule.
* Beside (ZL3b's words at IT2a's gaps): the issue defines it as the same rerun with the other word source. It would be a new unit set with no producer behind it. Held for the coordinator.

`findings.csv` is untouched. `rows.md` lists the wording to correct.
