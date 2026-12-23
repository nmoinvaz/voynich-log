# T1263 effect of each unstated convention

Each row changes one convention from the adopted set; counts are lines / paragraphs / later edges.

Adopted: {"atw": "keep", "gap": "dash", "lost": "drop", "order": "langfirst", "poolorder": "first", "pstart": "at", "unit": "at", "words": "az"}

| Convention | Setting | ZL3b | IT2a | GC2a | Note |
| --- | --- | --- | --- | --- | --- |
| words | az (adopted) | 4023 / 712 / 624 | 4023 / 746 / 626 | 4021 / 750 / 601 | keep only words made wholly of a-z (others are dropped from the line) |
| words | all | 4024 / 712 / 632 | 4023 / 746 / 626 | 4021 / 750 / 601 |  |
| lost | drop (adopted) | 4023 / 712 / 624 | 4023 / 746 / 626 | 4021 / 750 / 601 | paragraph-start flag of a line left with no words |
| lost | carry | 4023 / 712 / 624 | 4023 / 746 / 626 | 4021 / 750 / 601 |  |
| gap | dash (adopted) | 4023 / 712 / 624 | 4023 / 746 / 626 | 4021 / 750 / 601 | `<~>` removed (joined) or treated as a word break |
| gap | split | 4023 / 712 / 624 | 4023 / 746 / 626 | 4021 / 750 / 601 |  |
| pstart | at (adopted) | 4023 / 712 / 624 | 4023 / 746 / 626 | 4021 / 750 / 601 | `@` locus marker starts a paragraph (`pct`: only `<%>`; `star`: `@` and `*`) |
| pstart | pct | 4023 / 709 / 624 | 4023 / 744 / 626 | 4021 / 748 / 601 |  |
| pstart | star | 4023 / 717 / 623 | 4023 / 751 / 625 | 4021 / 755 / 600 |  |
| atw | keep (adopted) | 4023 / 712 / 624 | 4023 / 746 / 626 | 4021 / 750 / 601 | words holding an `@NNN;` glyph unit: keep, or make unreadable |
| atw | drop | 4023 / 712 / 624 | 4023 / 746 / 626 | 4021 / 750 / 601 |  |
