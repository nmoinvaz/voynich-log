# T1036 · Independent recount of T847

[Issue 639](https://github.com/nmoinvaz/voynich-log/issues/639) · [Plan](plan.md) · [Checks](checks.csv) ·
[Unstated steps](unstated.csv) · [Cells](cells.csv) · [Convention sweep](sweep.csv) · [Changed offsets](affected.csv)

**Supported.** A recount from the rule, without T847's code, reproduces every T847 number: parent sizes, lines lost
by reason, eligible lines, slots, different spans, different starts and affected lines in all four cells. The
first pass under conventions frozen in plan.md matched before any T847 script was opened. Different spans stay at
.15% and .36% of slots, below the 1% bar, and no cell has under 500 slots.

| Parent | Against ZL | Eligible lines | Affected lines | Slots | Different spans | Rate | Different starts | T847 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| T653 | IT2a | 1,221 | 3 | 9,097 | 14 | .154% | 11 | same |
| T653 | GC2a | 1,162 | 6 | 8,592 | 31 | .361% | 25 | same |
| T709 | IT2a | 1,251 | 3 | 9,213 | 14 | .152% | 11 | same |
| T709 | GC2a | 1,179 | 6 | 8,609 | 31 | .360% | 25 | same |

Parent samples: T653 808 A and 1,068 B lines; T709 850 A and 1,110 B. Lines lost (ZL only unreadable, other only,
both, different stream) are 70, 7, 8, 570 and 37, 160, 41, 476 for T653, and 100, 8, 14, 587 and 56, 189, 58, 478
for T709. Every affected line is a split balanced by a merge: f76r.32, f111v.32 and f116r.14 against IT2a; f40v.14,
f46v.2, f50v.5, f66r.59, f76v.28 and f116r.14 against GC2a. No affected line is a pure cut shift.

## Checks

[36 checks](checks.csv), all pass. No failing case.

| Check | Result |
|---|---|
| Parent sizes by section | 4 of 4 equal |
| Parent list (page, line, section, slots, T653 flag) against T847's parents.csv | 0 of 1,960 differ |
| Per-line rows, changed offsets, coverage and groups against T847's tables | 0 differ in each |
| Self-copies of ZL, IT2a and GC2a in both samples | 0 different spans |
| Reader reversed (other reading on the left) | same counts, all four cells |
| 40 plants of 5 or 6 one-glyph cut moves on real clean T709 lines against IT2a (Random 1036) | each adds exactly 2k spans, k starts, k lines |
| 20 synthetic inventories of 1,000 slots, 5 against 6 moves | 10 slots not above 1%, 12 slots above |
| Toys: compounds, cut inside a bench gallows, split plus merge, shift | pass |
| Decision rule: no cell above 1%, minimum 8,592 slots | supported |

## How independent

The recount is my own reader and counter, standard library only, written from the rule. T847's scripts were opened
only after the blind pass was committed (`a88fcb6d`). The rule points to earlier plans for the samples, so I read
the plans of T442, T637, T653, T681 and T709 and their README text, and used the stored T442 pooled GC table
(`results/t442/t442b_tables.json`, key GC) as data. T653's README told me that T442 splits at `<~>`. I did not read
any other script or count before the blind pass. The second pass compares my lines, offsets, coverage and groups with
T847's CSV tables, so that comparison is not independent evidence for how I chose conventions; the blind totals are.

## Unstated steps

[The full table](unstated.csv) holds 18 rows. Every convention I chose blind equals the reviewed code's. Five
conventions decide the numbers; the others change nothing.

| Step | Blind choice, equal to reviewed | If taken the other way |
|---|---|---|
| `[a:b]` | first reading | eligible lines fall by about 30 to 50 per cell; spans 11 and 28 |
| `{xy}` ligature | content kept | word unreadable: eligible 1,178, 1,135, 1,206, 1,152; GC spans 28 |
| `<->` and `<~>` | word breaks | parent lines 1,577 and 1,647; GC spans 51 |
| `,` | word break | parent lines 1,862 and 2,078; spans 0 and 3 |
| T653 readable first word | required | T653 against IT2a: 1,937 lines, 1,233 eligible, 9,194 slots |

Apostrophe, `<@H=n>` tags, whitespace and the glyph tokenizer (with or without bench gallows, or per letter)
leave all four cells unchanged, so their match proves nothing about them. The one difference in method is the
classifier for shifts versus split-merge cases: I count tokens between shared cuts, T847 compares the index of
shared cuts. They agree on every line.

## Limits

This is a recount of T847's counts. It does not widen T847's claim: the result covers fully readable lines with
equal glyph streams, 60% to 65% of the parent lines, and says nothing about the excluded lines. The samples overlap.
The convention sweep shows the counts depend on the spacing conventions above; a reading of `<->`, `,` or `[a:b]`
other than the shared one changes the lines that qualify.

## Run

From the worktree root, with Python 3.10 and no packages:

```sh
python3 -I -B scripts/t1036_blind.py DL results/t1036/blind.csv
python3 -I -B scripts/t1036_compare.py DL WT results/t1036
```

`DL` is `~/Source/voynich-log/dl`, `WT` this worktree. The compare run takes about 12 s. A second run into another
folder matched `blind.csv`, `checks.csv`, `cells.csv`, `sweep.csv` and `affected.csv` byte for byte.
