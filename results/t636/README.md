# T636 · Paragraph position accounts for the shortage in B

In Currier B, keeping each line's paragraph role brings consecutive gallows
openings close to expectation on both sides of the paragraph boundary.
The largest change is at breaks. The old shuffle put almost any line above
a paragraph start. In ZL it expected 101.504 pairs there. Keeping paragraph
roles on each page lowers that to 30.166, close to the observed 31.

In A the shortage persists inside paragraphs. The comparison across paragraph
breaks lacks power. “Avoidance” names a statistical shortage here. The result
does not establish a writer's intent.

| Section | Location | Reading | Count | Expected by role and type | Ratio | Lower-tail p | Ratio by role and page |
|---|---|---|---:|---:|---:|---:|---:|
| A | Inside | ZL3b | 10 | 17.883 | 0.559 | 0.00250 | 0.538 |
| A | Inside | IT2a | 11 | 18.360 | 0.599 | 0.00500 | 0.547 |
| B | Inside | ZL3b | 52 | 49.657 | 1.047 | 0.73913 | 1.005 |
| B | Inside | IT2a | 51 | 50.508 | 1.010 | 0.59270 | 0.988 |
| B | Across | ZL3b | 31 | 28.955 | 1.071 | 0.80360 | 1.028 |
| B | Across | IT2a | 33 | 32.344 | 1.020 | 0.65517 | 1.022 |

[Plan](plan.md) · [All controls, mobility and directed pairs](tables.md) · [Earlier baseline](../t635/README.md)

## What survives among the selected pairs

Within paragraphs in B, the excess for p above o, d or y largely disappears
after matching page and role. All six ratios fall between 1.00 and 1.07.
The q above ch pair remains frequent in both sections. These are descriptive
comparisons from a list selected on ZL. The readings cover the same manuscript.

| Within paragraphs | ZL3b page and role ratio | IT2a page and role ratio |
|---|---:|---:|
| A, q above ch | 2.249 | 2.291 |
| B, q above ch | 2.847 | 2.948 |
| B, q above sh | 2.503 | 2.542 |

## Checks and limits

The exact pool expectations matched exhaustive synthetic permutations.
Merging roles and moving the lower-line flag reproduced T635. The three
deliberate errors stopped their checks. Every planted reduction was feasible,
and no unmodified control triggered. Across A breaks the primary expectation
was only 4.601 in ZL and 6.217 in IT2a. Only 0/20 and 3/20 planted reductions
were detected there. The page version also failed. Those scores are withheld.
In the other cells at least 19/20 plants were detected in each reading and
shuffle. Mobility counts lines with an exchange partner, even if both open
with the same glyph. A dash in a directed ratio means zero expectation.

From this worktree with NumPy and the standard sibling checkouts, run

```sh
nice -n 10 python3 -I -B scripts/t636_roles.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl > /tmp/t636-repeat.md
status=$?
test "$status" -eq 1 && diff -u results/t636/tables.md /tmp/t636-repeat.md
```

The script exits 1 after printing the tables because A across failed calibration.
A fresh process gave identical output. Append `--mutate=self`, `--mutate=flag`
or `--mutate=plant` to the Python arguments to reproduce the separate failures.
