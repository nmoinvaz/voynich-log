# T1133: independent recount of T463's slot-grammar shares

**Verdict: supported** (under the reviewed code's convention for the unstated steps). Under my a-priori reading of the plan, 7 of 52 gating cells fail, all from one unstated step (`<~>`), which is a plan defect and not a failing check.

Plan: `plan.md` (written before any count; amended twice for control-parse steps, see U14, U15). Script: `scripts/t1133_recount.py` (counts), `scripts/t1133_compare.py` (checks.csv). Standard library only. T463's scripts were not imported. Zattera's code was not read or run. Zattera's concordance files were read as data for the controls.

Order of work: plan.md; controls; a-priori counts (`counts_apriori.json`); then I read `scripts/t463_slots.py` and `scripts/t442_ivtff.py` only to fix the unstated steps; then the reviewed-convention counts (`counts_reviewed.json`); then T463's `.md` table and, last, its `.json` for an extra count check. The only part of T463's code read before the a-priori counts was the slot alphabet constant (`scripts/t463_slots.py:21-22`).

## Controls (run first, both conventions identical)

| Control | Result |
|---|---|
| C1 classifier on his concordance Slot file | 27,114 / 3,249 / 954 tokens, 2,617 / 1,892 / 596 types, all six equal to his: pass |
| C2 EVA to Slot on his EVA file vs his Slot file | 31,317 tokens each, multisets equal: pass (after U14 and U15) |
| C3 shuffle floor, 20 seeded reps | regular tokens 28.5% (28.2-28.8) vs 86.6%: pass |

## Counts (reviewed convention; identical to T463's table in every cell)

| Row | Tokens | Types | Reg tok % | Sep tok % | Uns tok % | Reg typ % | Sep typ % | Uns typ % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b all | 38,071 | 7,561 | 81.8 | 14.0 | 4.2 | 42.7 | 43.3 | 14.0 |
| ZL3b A | 11,223 | 3,142 | 80.1 | 14.8 | 5.2 | 49.0 | 37.0 | 14.0 |
| ZL3b B | 23,675 | 4,797 | 84.7 | 12.2 | 3.1 | 49.1 | 40.5 | 10.5 |
| GC2a all | 39,689 | 7,123 | 84.0 | 12.0 | 4.0 | 45.0 | 40.7 | 14.3 |
| GC2a A | 11,430 | 3,069 | 80.8 | 14.1 | 5.1 | 49.5 | 36.6 | 13.9 |
| GC2a B | 25,025 | 4,428 | 87.4 | 9.7 | 2.9 | 53.4 | 35.7 | 10.9 |

Split tokens (before dropping unreadable): ZL3b 39,026 (97.6% readable), GC2a 40,701 (97.5%): equal to T463.

`checks.csv`: 52 gating cells (6 rows x 8, plus 4 split-total cells; the plan said "54 + 4", an arithmetic slip), 6 secondary cells (verified separable type share, all match), 54 extra cells (class counts against T463's JSON, read after counting; all 54 match under the reviewed convention). Under the a-priori reading: 45 of 52 gating cells match; failures are ZL3b all (tokens 38,065 vs 38,071; types 7,564 vs 7,561; split 39,020 vs 39,026) and ZL3b B (tokens 23,669 vs 23,675; types 4,799 vs 4,797; sep tokens 12.3 vs 12.2; reg types 49.0 vs 49.1). GC2a and ZL3b A match both ways.

The hypothesis' named numbers (regular tokens 81.8 and 84.0; regular types 42.7; A 80.1 and 80.8; B 84.7 and 87.4) all reproduce.

## Unstated steps (plan defects)

| ID | Step | T463 code's convention | My a-priori reading | Changed a count? |
|---|---|---|---|---|
| U1 | Slot alphabet per slot | `t463_slots.py:21`: q s d / o y / l r / k p t f / S C / K P T F / e E B / s d / o a / i J U / d l r m n / y | taken from there (no count possible without it) | Needed; C1 reproduces his counts with it |
| U2 | Glyph choice in a slot | first glyph matching the next char, one per slot | same | no |
| U3 | Conversion semantics | `str.replace` in listed order; also maps stray `c`, `h` to a filler | same, stray letters left to fail the readable test | no |
| U4 | `<~>` (6 in ZL3b, f34r.4 to .9) | splits like `<->` | removed, no split | **yes**: ZL3b all +6 tokens, -3 types; B +6 tokens, -2 types; 7 cells |
| U5 | Other tags (`<@H=2>` in GC2a) | removed | removed | no |
| U6 | `[a:b]`, nested `[{x}:@n;]` | first alternative, braces kept content | same | no |
| U7 | Pages without `$L` (30 in ZL3b) | in whole text only | same | no |
| U8 | GC2a unit lookup | one unit per char (`@nnn;` as one), unmapped to `?` | same | no |
| U9 | Empty strings | skipped | skipped | no |
| U10 | Counter for verified separable in A and B | the subset's own | same | no (secondary column matches) |
| U11 | Locus pattern | `f\w+`, type letter `[A-Z]\w?` | any `<f..,..>` line | no |
| U12 | Control file parse | latin-1, `;c` lines | utf-8, `;c` lines | no |
| U13 | `$L` for GC2a | ZL3b's headers | same (headers agree in both files) | no |
| U14 | `!` in his EVA file | removed (`clean_units`) | first unreadable, amended after C2 failed | control 2 only |
| U15 | Space left after a tag | skipped (whitespace dropped) | first kept, amended after C2 failed | control 2 only |
| U16 | Name of the source | plan cites a "README"; `results/t463` has none | used `t463_slots.md` | no |

Only U1 and U4 are material. A reader following T463's plan alone would get ZL3b all at 38,065 tokens, not 38,071.

## Scope and limits

- Exact counts throughout. Monte Carlo only in C3 (seeded; margin 58 points).
- Not recounted: T463's exploratory tables (size-matched, dot-only, IT2a), the published 86.6% baselines, and the move table (arithmetic on printed shares).
- Both ZL3b and GC2a counts depend on one parse of T442b's GC table, which T463's plan names but does not reproduce.
- Two runs of every script give byte-identical `counts_*.json`, `controls_*.md` and `checks.csv`.

## Files

`plan.md`, `reviewed_convention.json`, `counts_apriori.json`, `counts_reviewed.json`, `controls_apriori.md`, `controls_reviewed.md`, `checks.csv`, this README.
