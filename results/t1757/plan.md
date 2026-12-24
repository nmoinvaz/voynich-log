# T1757 plan: do ordinary scribes abbreviate more as a paragraph goes on?

Issue #1363. A new test, not a recount. It is the scribes' version of T1642's build-up and T1659's reset.
The issue's first step is to record how each source marks paragraph blocks and which manuscripts qualify.
Fewer than 4 qualifying manuscripts ends the task there. Nothing is decoded.

"Choice" marks a step the issue leaves open.

## What had been seen when this was written

* T1752's and T1736's counts and per-page values.
* **Layout counts from the files**, taken while finding where blocks are recorded: region types, blocks per
  column, lines per block, stacked blocks. The qualification rule below was written **after** these.
* No word's form against its place in a block, column or paragraph.

## How each source marks blocks

| Source | Manuscripts | What the file records | Paragraph block |
|---|---|---|---|
| Berlin TEI (`t652_berlin`) | D1, D4 | `surface` > `zone type="page"` > `line` | none; one zone per page |
| Herne sheet (`t652_herne`, plain) | H1, H3, H4, H5, H7, H9, H11, H12, H13 | one row per layout region: `region_type`, `coordinates`, `text` | a row tagged `region_type` = `paragraph` |

* A Herne row with no `region_type` is not tagged, so it is not a paragraph block. T1731's loader reads such
  rows as paragraphs for the word counts; the block rule here does not.
* The corpus is T1752's 11 manuscripts. CREMMA Latin is not among them (no expansions).

## Columns and blocks

* A page is one `image_filename` and `folium`.
* **Choice**: two blocks share a column when their x-ranges overlap by more than half of the narrower.
* **Choice**: two blocks are stacked when their y-ranges overlap by at most half of the shorter. A block
  lying over another is the same place recorded twice.
* A block with no line of text is not counted.

## Qualification

The issue: "a manuscript whose files give no more than one such block per page or column is left out and
counted".

**Choice**: a manuscript qualifies if **more than half** of its columns hold two or more stacked text
blocks. Else its `paragraph` regions are its text columns, and "glyphs since the paragraph began" would be
glyphs since the column's top.

The looser readings are counted beside it, so the coordinator can overrule:

* any one column with two stacked text blocks;
* any one column with two blocks of any kind (empty or overlapping ones included);
* any one column with two stacked blocks of at least 2 lines.

For each manuscript the census also gives the lines that sit under another block in their column, and the
lines at least 2 lines under the column's top. These are the only lines where a block start and a column
start can differ by more than a line.

## Decision

| Qualifying | What happens |
|---|---|
| fewer than 4 | stop: **undecided**, the test cannot be decided. No size check, forecast, control or score |
| 4 or more | plan the size check, forecast, control and score, and push that before any form is read |

No form is read against its place in this step, so a different ruling on the choice can still run the test
blind.

## Data and commands

The files of `results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`, checked on every run.
`scripts/t1757_blocks.py` imports T1752's script for its loaders and stops unless these hashes hold.
T1752's own pins cover the loaders under it.

| Reused file | SHA-256 |
|---|---|
| `scripts/t1752_pool.py` | `95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c` |
| `results/t1752/manuscripts.json` | `a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3` |

Python 3.14, standard library, `nice -n 10`, one process.

```
python3.14 -B -s scripts/t1757_blocks.py check
sh scripts/t1757_run.sh <dl> results/t1757 <scratch>
```

The run script writes `blocks.json` under `PYTHONHASHSEED=0`, makes it again under seeds 1 to 4 and
compares each with `cmp`.
