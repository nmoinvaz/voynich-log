# T1757: do ordinary scribes abbreviate more as a paragraph goes on?

**Verdict: undecided.** The corpus does not mark paragraphs. None of T1752's 11 manuscripts qualifies,
and the issue needs at least 4. No size check, forecast, control or score was run, and no word's form was
read against its place. Rule and choices: [plan.md](plan.md).

## How the sources mark blocks

* **Berlin TEI (D1, D4):** one `zone type="page"` per surface, with the lines directly under it. No
  paragraph block.
* **Herne sheets (the other 9):** one row per layout region, with `region_type` and `coordinates`. A
  `paragraph` region is in practice the text column.
* **H4 and H5:** no row has a `region_type` among the works read. They have no tagged paragraph block.

## Deciding values

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Qualifying manuscripts | 0 of 11 | at least 4 | **not decidable** |

| ID | Tagged blocks | Columns | Columns with stacked text blocks | Lines | Lines 2+ below column top | Qualifies |
|---|---:|---:|---:|---:|---:|---|
| D1 | 0 | | | 1,544 | | no |
| D4 | 0 | | | 1,382 | | no |
| H1 | 242 | 240 | 0 | 11,637 | 0 | no |
| H3 | 24 | 21 | 1 (4.8%) | 511 | 5 | no |
| H4 | 0 | | | | | no |
| H5 | 0 | | | | | no |
| H7 | 448 | 446 | 2 (0.4%) | 9,882 | 0 | no |
| H9 | 88 | 88 | 0 | 1,672 | 0 | no |
| H11 | 337 | 315 | 2 (0.6%) | 7,901 | 0 | no |
| H12 | 752 | 645 | 54 (8.4%) | 10,129 | 31 | no |
| H13 | 357 | 357 | 0 | 10,916 | 0 | no |

The bar per manuscript is more than half of its columns. The highest is 8.4%. Full counts:
[blocks.json](blocks.json).

## The looser readings

The issue says a manuscript whose files give "no more than one such block per page or column" is left out.
The plan reads this as the usual column. Read as "any column at all", the count changes:

| Reading: any one column has | Manuscripts | Count | Decidable |
|---|---|---:|---|
| two stacked blocks of at least 2 lines | H3, H12 | 2 | no |
| two stacked text blocks | H3, H7, H11, H12 | 4 | yes |
| two blocks of any kind | H1, H3, H7, H11, H12 | 5 | yes |

The plan did not take these, and the numbers show why. Over H3, H7, H11 and H12:

* 990 of 28,423 lines (3.5%) sit under another block in their column.
* 36 lines (0.13%) sit 2 or more lines below the column's top. For the rest of the 990, the block above is
  a single line.

So on nearly every line, "glyphs since the paragraph began" is within one line's glyphs of "glyphs since
the column's top". A score on these four would measure position down the column and name it a paragraph.

## Untagged rows

T1731's loader also reads rows without a `region_type` as paragraphs. Taken as blocks on their own, they
do not change the count. Their shares of columns with stacked text blocks are H3 14 of 110, H4 29 of 262
and H5 9 of 175, all far under half.

## What this does not show

* Nothing about whether scribes abbreviate more as a paragraph goes on. The hypothesis is untested.
* That these manuscripts have no paragraphs. Their transcriptions' layout regions do not mark them.
* A follow-up needs a source that marks paragraphs, or a fixed rule for finding them in this one. Neither
  was looked for here.

## Notes on the plan and the brief

* The qualification rule was written after the layout counts had been seen, because those counts showed
  the choice mattered. No form was involved. A different ruling can still run the test blind.
* The issue assumed the files' paragraph regions are paragraphs. They are columns.
* The assignment message had the issue number blank. The branch is `runs/i1363-t1757`.
* No bar was changed.

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, one process. `<dl>` is
`~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1757_blocks.py check` | 0 |
| `sh scripts/t1757_run.sh <dl> results/t1757 <scratch>` | 0 |

The run makes `blocks.json` under `PYTHONHASHSEED` 0 to 4. All five are byte-identical.
