# T1102 · Does T725 reproduce on a replay of its own scripts?

**supported.** The replayed gate.md, tables.md and observed.json are byte-identical to results/t725/. The decisive
figures (aiin opens B's continuing lines 1.72, 1.67 and 1.79 times as often) reproduce exactly. One side figure in the
old text does not follow from the old tables: a range given as .4 to 1.6 is .5 to 1.6.

[Plan](plan.md) · [Comparison](replay/compare.md) · [Issue #705](https://github.com/nmoinvaz/voynich-log/issues/705)

## Files

| File | Against results/t725/ |
|---|---|
| replay/gate.md | byte-identical |
| replay/tables.md | byte-identical |
| observed.json (hash in replay/texts.sha256, not committed) | byte-identical |
| replay/t725.svg | one footnote line differs: the machine name and OS version |

## Compared numbers

The full scope, no subset. scripts/t1102_check.py wrote this table from the replayed outputs.

| Number (README, F817) | Logged | Replayed | Match |
|---|---|---|---|
| aiin ratio ZL, IT2a, GC2a | 1.72 1.67 1.79 | 1.72 1.67 1.79 | yes |
| ain ratio ZL, IT2a, GC2a | 1.22 1.20 1.29 | 1.22 1.20 1.29 | yes |
| or ratio ZL, IT2a, GC2a | 1.95 1.91 1.98 | 1.95 1.91 1.98 | yes |
| ol ratio ZL, IT2a, GC2a | 1.53 1.64 1.57 | 1.53 1.64 1.57 | yes |
| ar ratio ZL, IT2a, GC2a | 1.20 1.23 1.20 | 1.20 1.23 1.20 | yes |
| al ratio ZL, IT2a, GC2a | 0.74 0.73 0.68 | 0.74 0.73 0.68 | yes |
| y ratio ZL, IT2a, GC2a | 0.80 0.80 0.77 | 0.80 0.80 0.77 | yes |
| air ratio GC2a; l ratio GC2a | 2.45 0.59 | 2.45 0.59 | yes |
| ZL length aiin ain or ol ar al y | +.265 +.044 +.052 +.065 +.029 -.029 -.104 | +.265 +.044 +.052 +.065 +.029 -.029 -.104 | yes |
| aiin length of whole excess, ZL IT2a GC2a | .265/.242 .246/.244 .246/.209 | .265/.242 .246/.244 .246/.209 | yes |
| ar call GC2a | ns | ns | yes |
| one-glyph units rising in any B reading | none | none | yes |
| verdict | long-unit habit | long-unit habit | yes |
| ZL3b extra aiin openers; from daiin and saiin | 85; 68 | 85; 68 | yes |
| IT2a extra aiin openers; from daiin and saiin | 80; 61 | 80; 61 | yes |
| GC2a extra aiin openers; from daiin and saiin | 76; 54 | 76; 54 | yes |
| sol, sar, sain, sor times their rate | 3.8-7.8 | 3.8-7.8 | yes |
| qokain, qokaiin, okaiin times their rate | 0.4-1.6 | 0.5-1.6 | **no** |
| gate found, First, B then A | 20 20 20 20 20 20 | 20 20 20 20 20 20 | yes |
| gate found, Final, B then A | 15 18 16 1 11 0 | 15 18 16 1 11 0 | yes |
| planted unit in all 12 cells | aiin | aiin | yes |
| ZL3b B final, noisy shuffles | 4 | 4 | yes |
| A: or ratio range | 1.78-1.83 | 1.78-1.83 | yes |
| A: aiin ratio range | 1.08-1.13 | 1.08-1.13 | yes |
| A: or rises, aiin does not, y falls | yes | yes | yes |
| without paragraph-first, B aiin range | 1.81-1.91 | 1.81-1.91 | yes |
| without paragraph-first, IT2a ain BH p | .094 | .094 | yes |
| without paragraph-first, ar passes in | 0 readings | 0 readings | yes |
| middle units as long, verdict | long-unit habit | long-unit habit | yes |
| final B: y ratio range | 1.16-1.20 | 1.16-1.20 | yes |
| final B: aiin ratio range | 0.88-0.99 | 0.88-0.99 | yes |
| final GC2a am ratio | 5.4 | 5.4 | yes |
| final ZL3b-B am openers/expected | 25/5.6 | 25/5.6 | yes |
| final IT2a-B am openers/expected | 29/6.5 | 29/6.5 | yes |
| GC2a air expected openers | 12.7 | 12.7 | yes |

## What disagrees with the text

The range for `qokain`, `qokaiin` and `okaiin`, given as 0.4 to 1.6 times their expected rate:

- Logged: results/t725/README.md:42 and findings.csv:818 (F817).
- Tables: the lowest of the three words is .514 (`okaiin`, GC2a), results/t725/tables.md:220 and the same line of
  replay/tables.md. The highest is 1.559 (`qokaiin`, GC2a).
- Likely cause: `okain` (GC2a .395, tables.md:230), which the sentence does not name. This is a guess.

The replay does not differ from the old tables here, so it does not bear on the verdict. No decisive number depends
on it.

## Commands

From the worktree root:

```sh
run_units() {
    nice -n 10 uv run -q --no-project --python 3.14 --with numpy==2.3.5 python -I -B scripts/t1102_t725_units.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_units fixture                                                  # exit 0
run_units gate > results/t1102/replay/gate.md                      # exit 0
run_units score > results/t1102/replay/tables.md                   # exit 0
nice -n 10 python3 -B scripts/t1102_t725_graph.py > results/t1102/replay/graph.txt   # exit 0
run_units score --mutate=F                                         # exit 1, for each F below
nice -n 10 python3 -B scripts/t1102_check.py > results/t1102/replay/compare.md       # exit 0
```

The six faults each stopped the run, as the old result file says (replay/run.log): unit, tail, bh, plant, verdict,
length.

## Changes to the old scripts

The old scripts are unchanged. Two sed-patched copies keep results/t725/ from being written:

- scripts/t1102_t725_units.py: observed.json goes to results/t1102/replay/.
- scripts/t1102_t725_graph.py: reads and writes results/t1102/replay/.

## Run notes

- Ledger 1c54f06a, research checkout 816e49d8, one process at nice -n 10, no solver.
- The first gate run was stopped before any output, and the step cap was raised (plan.md, amendment). The Mac's load
  was about 200. The second run took about 15 minutes of wall time.
