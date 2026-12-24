# T1611: does a scribe saving room pick the shorter spelling as the line fills?

**Verdict: mixed.** In IT2a (deciding) the longer twin is not written further left in the line. The count of
pairs with d > 0 is 77 of 150, above the null median (75) and below its 99th percentile (91). The
token-weighted mean d is -.0034, below the null 99th percentile (+.0089). No general room-saving habit shows
at the size the control detects (+.03). The effect is not refuted either, by the rule's count test.

Plan: `plan.md`, written before any twin list or value; unchanged. The positive control was scored first.

## Positive control (IT2a, deciding)

| Check | Bar | Observed | Result |
|---|---|---:|---|
| Planted copies passing (C and D above null q99) | at least 18 of 20 | 20 of 20 | pass |
| Unplanted copies passing | at most 1 of 20 | 0 of 20 | pass |
| Mean planted D (nominal +.03) | information | +.0284 | |
| Mean planted C | information | 115.1 | |
| Mean unplanted D / C | information | +.0002 / 74.0 | |

Expected margin stated in the plan before the control: planted D +.03 against q99 +.0089 (margin +.0211,
ratio 3.38); expected planted C 116.5 against q99 91. ZL3b control also passed (20 of 20, 0 of 20).

## Deciding values (IT2a)

150 twin pairs (23 dropped as word-initial q), from 143 types with at least 30 mid-line tokens in 3,833 lines
and 25,726 mid-line tokens. At least 15 pairs, so the rule applies.

| Statistic | Observed | Null median | Null q99 | Bar | Met |
|---|---:|---:|---:|---|---|
| C, pairs with d > 0 | 77 | 75 | 91 | supported: above q99; refuted: at or below median | neither |
| D, token-weighted mean d | -.0034 | +.0001 | +.0089 | supported: above q99 | no |

Rule order: pairs (150, ok), control (pass), supported (no), refuted (C 77 > 75, no), so mixed.

## Exploratory and not deciding

ZL3b (exploratory): 155 pairs, C 86 (null median 77, q99 91), D -.0017 (q99 +.0067). Also mixed.

By Currier language (pairs with both twins present; the same shuffles supply the null):

| Corpus | Language | Pairs | C | C median | C q99 | D | D median | D q99 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| IT2a | A | 124 | 61 | 62 | 76 | -.0092 | +.0003 | +.0208 |
| IT2a | B | 150 | 72 | 75 | 90 | -.0036 | -.0002 | +.0119 |
| ZL3b | A | 128 | 63 | 64 | 76 | -.0066 | +.0000 | +.0176 |
| ZL3b | B | 155 | 80 | 77 | 91 | -.0012 | -.0003 | +.0106 |

By inserted unit, IT2a (pairs, C, D, null q99 of D for that group; no multiplicity correction, 14 groups):

| Unit | Pairs | C | D | q99 D |
|---|---:|---:|---:|---:|
| d | 26 | 3 | -.0473 | +.0133 |
| e | 34 | 20 | +.0104 | +.0138 |
| o | 17 | 9 | +.0105 | +.0257 |
| l | 15 | 13 | +.0162 | +.0278 |
| ch | 14 | 10 | +.0339 | +.0219 |
| i | 11 | 5 | +.0025 | +.0256 |
| sh | 6 | 6 | +.0604 | +.0337 |
| k | 6 | 2 | -.0328 | +.0405 |
| r | 6 | 5 | -.0066 | +.0390 |
| cth | 5 | 0 | -.0399 | +.0461 |
| ckh | 4 | 1 | -.0225 | +.0493 |
| a, s, y | 2, 2, 2 | 1, 0, 2 | -.0142, -.0548, +.0255 | .067, .057, .094 |

The unit groups do not move together. Words with an inserted d (18 medial, 8 word-initial) sit further right when
longer (3 of 26 pairs the other way), and words with an inserted ch or sh sit further left. Those two inserted
units are the glyphs of Feaster's drift, so a unit effect is the simpler account; it is not a length effect. The
unit table is descriptive: group nulls are not corrected for 14 groups and several groups hold under 10 pairs.

## What the plan did not settle

- Plant: the plan's level scheme (a type of level h makes h passes of left swaps, probability .22 to .35 per
  pass) realized mean D +.0284 against the nominal +.03, because swapped neighbors are not corrected.
  The bar was met by a wide margin, so this does not bear on the verdict.
- Twin pairs share types, so the C count is not a count of independent pairs. The shuffle null contains that.
- A positive result would not have separated room saving from a spelling habit tied to place in the line.
- Nothing in the plan proved wrong. No bar was changed.

## Commands and exit codes

All from the worktree root, `nice -n 10 python3 -I -B scripts/t1611_run.py STAGE dl results/t1611`:

| Stage | Exit | Time | Output |
|---|---:|---:|---|
| twins | 0 | 0.4 s | `twins.csv`, `twins_zl3b.csv`, `twins_dropped*.csv` |
| null | 0 | 27 s | `null_it2a.json`, `null_zl3b.json` |
| control | 0 | 1.6 s | `control_it2a.json`, `control_zl3b.json` |
| score | 0 | 0.3 s | `score.json`, `pairs_it2a.csv`, `pairs_zl3b.csv` |

Reproducibility: the four stages were rerun into a fresh folder with PYTHONHASHSEED 0, 1, 2, 3 and 4.
All eleven output files are byte-identical to the first run in all five reruns (cmp, no differences).
The script sorts every set it iterates, so no value depends on set order.

Parse reading (details in plan.md): `<->` and `<~>` read as word breaks; commas as word breaks; ZL `[a:b]` as a;
ZL `{..}` keeps its contents; any word with a character outside a-z dropped before positions are counted.
Glyph units: cth ckh cph cfh ch sh, else single letters. Lines: P-type loci with marker @ or +.
