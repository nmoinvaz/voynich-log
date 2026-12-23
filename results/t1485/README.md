# T1485: recount of T396

**Verdict: supported.** All 42 deciding checks pass and the call
control-failed follows. The other 47 checks pass too. There is no failing
case.

The counts below follow the reviewed code's convention at the steps T396's
report and row leave open. The blind reading gives the same labels and the
same call, but not the same pair counts.

| Control | Result | Seeds with that control outcome (of 40) |
|---|---|---:|
| Odometer | odometer-like, pass | 40 |
| Copy-modify | undecided, FAIL | 40 |
| Independent columns | fresh choice, pass | 39 |

Copy-modify never has more than 2 of 5 slots at 1.2 in any seed (33 seeds
have 1, 7 have 2); the rule needs 3. Independent columns miss the .9-1.1
band in 1 seed of 40, so that pass is not certain for every seed.

| Voynich pairs | ZL A | ZL B | IT2a A | IT2a B | Generators |
|---|---:|---:|---:|---:|---:|
| T396 and reviewed convention | 8,342 | 18,947 | 8,234 | 18,789 | 9,637 |
| Blind reading | 8,287 | 19,404 | 8,232 | 18,945 | 9,799 |

## Run

From the repository root, Python 3.14.5, standard library, one process:

    nice -n 10 python3 -I -B scripts/t1485_recount.py ~/Source/voynich-log/dl results/t1485/blind.csv
    nice -n 10 python3 -I -B scripts/t1485_checks.py ~/Source/voynich-log/dl results/t1485

Both exit 0. Each was run twice with byte-identical outputs (cmp). No count
depends on set order, so no hash-seed spread is reported.

plan.md was committed first, then the blind pass (blind.csv, blind.log),
both pushed before the T395 and T396 code was opened. Before the blind pass
only the docstrings of t396_slot_carry.py and t395_slot_columns.py were
read, for the slot rule. The logged values were known from the report.

The recount imports nothing from the reviewed scripts. t1485_checks.py
imports only t1485_recount.py.

checks.csv has one row per value. checks.log is the printed summary. Timm's
row is taken as printed.

Voynich values use 2,000 shuffles and control values 40 seeds; T396 used
200 shuffles and one seed (396).

The loader that reproduces the values keeps the letters inside braces. It
is the one in scripts/t328_gap_junction.py, unchanged since before T396 was
logged, so there is no separate older-loader reading to report.

## Unstated steps

Neither the report nor the row states these. unstated.csv gives the effect
of each.

| Step | Reviewed code |
|---|---|
| Lines | paragraph (P) loci only, pages named f<number> (t328_gap_junction.py:15-19) |
| Words with ?, apostrophe or @NNN; | removed, so their neighbors become adjacent (t328_gap_junction.py:26) |
| Tags other than <-> | deleted, not split (t328_gap_junction.py:22) |
| Odometer ring "in order of use" | most used value first (t396_slot_carry.py:71) |
| Copy-modify start | first 8 words drawn fresh (t396_slot_carry.py:79) |
| Seeds | one run, one stream seeded 396 (t396_slot_carry.py:24) |

The slot rule itself (which units are core, mantle and crust, and where a
block goes without a gallows) is stated only in T395's script docstring,
not in results/t395/t395.md.

## Text slips

Neither changes a number or the call.

1. findings.csv:420 (F419): "the copy-modify control carried over only its
   endings (crust suffix O/E 1.32; mantle 1.17, core 1.15)". The core is not
   an ending, and the same row of t396.md also has crust prefix 1.12. Only
   the mantle prefix (1.01) stays at chance.
2. findings.csv:420 (F419): "Timm's own lines show the same shape". Timm
   shares the crust suffix carry (1.28) but not the crust prefix carry (1.00
   against the Voynich's 1.04-1.06).
