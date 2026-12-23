# T1081 · B aiin control gate

**Supported.** All [24 checks](checks.csv) matched. The control
detected every completed plant. All misses were trials where at least
one first-glyph group lacked enough eligible lines to plant the full
increase. GC2a also gave one detection before planting. This verifies
the gate alone. T733 remains **undecided**. No observed contrast,
section A or other target was scored.

| Reading | Kept | Expected | Added | Completed / 20 | Found / 20 | Mean ratio | Unplanted hits |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 610 | 60.72 | 31 | 18 | 18 | 1.515 | 0 |
| IT2a | 618 | 58.00 | 28 | 19 | 19 | 1.475 | 0 |
| GC2a | 575 | 52.94 | 26 | 19 | 19 | 1.504 | 1 |

Each reading reached 16 detections or more. [Controls](controls.csv)
give full precision. The mean covers completed plants only.
[Trials](trials.csv) gives each simulated ratio and its 95% percentile
interval over whole-page draws. Blank planted fields mean the exchange
was infeasible. The [plan](plan.md) fixes all tolerances.

## Independence and controls

I wrote T715 and T632. My T763, T793, T794, T807, T809 and T883
inventories covered this area, including T794's paragraph screen.
I read the published T733 results and gate. Other runners produced
T733 and parent T725. After filing I inspected the conventions in
T733 and the delegated readers. The new Python standard-library
implementation shares input files, conversion data, definitions,
seeds and reference values. It imports no reviewed code.

Commit `fcc0a237` froze the [toy checks](toy.csv) before any count.
Admitting different initial glyphs failed the eligibility toy.
The real gate uses only target positions in each sorted inventory.
It tracks replacement indices without rewriting words.
The replay matched all saved CSVs byte for byte.

## Unstated steps

I count each parsing row below as a T733 plan defect. The original
plan delegates them to earlier readers.

| Parsing step | Reviewed convention |
|---|---|
| Page and line | Use each file's B headers on numbered r/v pages with optional panel digit. Accept P locators. Break on a page change, `@` prefix, `<%>` or after `<$>`. |
| Text | Keep first bracket readings and brace contents. Drop comments, tags and whitespace. Periods, commas and both drawing gaps separate words. Keep unreadable positions until edge selection. |
| GC2a and readability | Map native units through T442's GC table, treating three-digit rare codes as single units. Missing entries become question marks. Only lowercase letter strings qualify. |
| Line selection | Count readable interior words in B. For readable junctions mark an unseen next opener or one less frequent than the join. Trim such an opener. Require readable ends, four readable words and a next line in the paragraph with a readable unmarked opener. |
| Glyph and ending | Take cth, ckh, cph, cfh, ch and sh before singles. Remove the first glyph. Use the terminal match of `([ao]?i*[nrlmsg]\|y)$` or a dash if absent. Sort those strings before marking aiin slots. |

For reproducibility, process glyph groups alphabetically. Consume a
target-slot draw for each selected line, including single choices.
Stop at the first shortage without undoing earlier draws. Reuse
page draws indexed in order of first appearance. The lower endpoint
must exceed one strictly.

## Inputs and replay

[Hashes](inputs.csv) identify the ledger transcriptions and shared
conversion table. Run from the worktree root.

```text
/Users/nathan/Source/voynich-log/dl/ivtff/
├── ZL3b-n.txt
├── IT2a-n.txt
└── GC2a-n.txt
results/t442/
└── t442b_tables.json
```

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1081_recount.py --toy
nice -n 10 python3 -I -B scripts/t1081_recount.py --verify
```

Omit `--verify` to regenerate control outputs. The negative check below
must exit 1 on the synthetic inputs.

```sh
nice -n 10 python3 -I -B scripts/t1081_recount.py --mutate
```
