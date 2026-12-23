# T1500: recount of T207 (page-turn overlap)

**Verdict: supported.** 60 of 60 deciding rows match, none fail. The control gate fails as
logged (Timm's generated text reads topical, not copying), so T207's control-failed call follows.

All values are judged under the reviewed code's conventions. My blind pass, made with my own
readings of the unstated steps, did not reproduce the turn counts (see below).

## Recount (seed 1500, braces kept)

| Text | Turns | Exact obs / null | Exact excess | z | Variant obs / null | Variant excess | z | Reading |
|---|---:|---|---:|---:|---|---:|---:|---|
| Latin Bible | 481 | 2948 / 1699.8 | +0.73 | 32.6 | 1552 / 1394.0 | +0.11 | 4.3 | topical |
| Timm | 53 | 408 / 210.6 | +0.94 | 13.9 | 729 / 581.8 | +0.25 | 7.0 | topical |
| Voynich A | 100 | 609 / 516.8 | +0.18 | 3.2 | 1729 / 1639.9 | +0.05 | 1.1 | topical |
| Voynich B | 68 | 609 / 592.2 | +0.03 | 0.4 | 1586 / 1569.9 | +0.01 | 0.1 | unclear |

The committed loader keeps the letters inside `{...}`, and the logged counts need it. With them
deleted, Voynich A observed is 621 exact and 1752 variant, B 614 and 1605
(`braces_deleted` column of checks.csv); Latin and Timm do not use that loader.

## Blind pass (before reading any T207 code)

| Text | Turns (T207) | Exact excess, z | Variant excess, z | Reading |
|---|---|---|---|---|
| Latin | 168 (481) | +0.21, 5.3 | -0.07, -1.3 | topical |
| Timm | 41 (53) | +0.19, 2.5 | +0.10, 1.2 | unclear |
| Voynich A | 100 (100) | +0.24, 5.3 | +0.11, 2.6 | topical |
| Voynich B | 61 (68) | +0.06, 1.1 | +0.06, 0.8 | unclear |

The blind observed sums also include turns that had no eligible null page (Latin 6, A 1, B 1),
which inflates those excesses slightly. The control gate fails in the blind pass too. The Timm values depend strongly on how the
control text is cut into pages, which T207's report and row do not state.

## Exploratory, tried after seeing results

- Seed 207 in my code, drawn in the reviewed code's order, reproduces all four rows of the
  report's table character for character (`conv_keep_207.json`).
- Under the report's wording (actual first and last paragraph of each page, then 20 words or
  more), with the other conventions unchanged: A 99 turns, exact +0.18 (z 3.5), variant +0.05
  (z 1.2), topical; B 62 turns, exact +0.06 (z 0.8), variant +0.02 (z 0.2), unclear.

## Text slips

- `results/t207_208.md:3` says "Last paragraph of a page vs the first of the next (both >= 20
  words)". The code drops paragraphs under 20 words and pairs the last and first of the rest.
- `results/t207_208.md:7` and `:8` call the controls "Latin Bible pages" and "Timm generator
  pages". Both are 200-word blocks of five 40-word pieces, and the Latin covers Genesis to
  Deuteronomy only. Neither the report nor the row says so.

## What ran

From the repository root, Python 3.14 standard library, one process at nice 10:

```sh
sh scripts/t1500_run.sh results/t1500     # exit 0
sh scripts/t1500_run.sh <scratch>         # exit 0; cmp of every json and checks.csv: identical
```

No value depends on set or dict order (sets are only counted), so no hash-seed spread was run.
T207's script and its imports were read after the blind pass was pushed and were never run.

Inputs: `dl/ivtff/ZL3b-n.txt` (same bytes as the research archive's copy that T207 read),
`dl/bible/Latin.xml`, and `voynich_phase6/data/timm_generated_text.txt` from the research archive.

Files: `plan.md` (tolerances, pushed before any count), `blind.json`, `conv_*.json`,
`checks.csv`, `unstated.csv`, `explore_stated_rule.json`.
