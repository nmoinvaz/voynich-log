# T1448: recount of T110 and T116 (issue #1051)

## Verdict

**Supported, under the logged-era loader.** Every deciding value in `results/t109_112.md` (T110) and `results/t113_116.md` (T116) reproduces, and both calls follow. The T110 rows reproduce to the last printed digit at wrap seed 1. The T116 means and percentiles reproduce to the whole percent over wrap seeds 0 to 19.

The logged numbers reproduce only with the loader as it ran when they were logged: letters inside `{...}` deleted, before T796 kept them. Under the committed loader (letters kept) 28 of 68 checks fail (24 exact rows, 4 Voynich reference rows), none of them a deciding draw-tolerance row. Those values equal `results/t796/raw/current/`. See "Both readings" below.

## Acceptance

| Check | Result |
|---|---|
| plan.md committed before any count | yes (8785a22a) |
| Blind pass committed before reading the reviewed code | yes (e72a7bd7) |
| Deciding rows, logged-era loader (T110 last info and kept, T116 mean/P10/P90, 20 rows) | 20 of 20 within tolerance |
| Exact rows, logged-era loader (32 T110 seed-1 and T116 order-statistic rows, 12 Voynich reference rows) | 44 of 44 match to the printed digit |
| T116 call (F113 supported: all four means at or over 80%) | follows: 90.3, 88.4, 85.1, 87.1 |
| T110 call (F107 undecided: last info under 0.5% everywhere; wraps straddle the 50% and 80% cuts) | follows: last info at most 0.26%; Latin B wraps span 39% to 161% |
| Two runs byte-identical | yes (recount.json for both readings, checks.csv, tables.md) |
| Voynich reference (T106 gate) | A and B match exactly under the logged-era loader |

`checks.csv` holds all 136 rows (68 per reading) with target file:line. The logged-era reading has no failing row.

## Values (logged-era loader)

| Text | Lines | Pairs | Last info | First info | Kept, seed 1 | 20 wraps mean | P10 | P90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Latin A | 4,486 | 4,345 | 0.2% | 0.2% | 61% | 90% | 61% | 106% |
| Italian A | 4,504 | 4,363 | 0.3% | 0.2% | 109% | 88% | 69% | 99% |
| Latin B | 3,422 | 3,281 | 0.2% | 0.2% | 47% | 85% | 45% | 146% |
| Italian B | 3,428 | 3,288 | 0.2% | 0.2% | 72% | 87% | 72% | 105% |

Voynich A: 1,557 lines, 7.2 words per line, first 2.5%, last 2.1%, kept -9% (1,443). B: 2,467, 9.3, 3.9%, 2.6%, 6% (2,385). All as in `results/t106.md`.

## Both readings

| Text | Logged-era: seed 1 / mean / P10 / P90 | Committed (letters kept): seed 1 / mean / P10 / P90 | Committed lines (pairs) |
|---|---|---|---|
| Latin A | 61 / 90 / 61 / 106 | 77 / 86 / 60 / 103 | 4,506 (4,365) |
| Italian A | 109 / 88 / 69 / 99 | 74 / 87 / 67 / 109 | 4,509 (4,368) |
| Latin B | 47 / 85 / 45 / 146 | 130 / 100 / 56 / 153 | 3,416 (3,276) |
| Italian B | 72 / 87 / 72 / 105 | 122 / 96 / 72 / 122 | 3,428 (3,288) |

Voynich under the committed loader: A kept -6% (was -9%), B 2,466 lines, 2,384 pairs, kept 7% (was 2,467, 2,385, 6%). Last info stays under 0.5% for all four texts in both readings. The F113 call (all means at or over 80%) follows in both. `tables.md` has the full tables including min and max of the 20 wraps.

## Tolerances

Written in plan.md before any count. The reviewed code ran 1 wrap for T110 and 20 for T116 (read after the recount), as the plan assumed. Because my seed-1 wrap and sample are the reviewed ones, T110 also gets an exact seed-1 comparison, which is stronger than the plan's mean-of-20 test. Both are in `checks.csv` ("exact" and "deciding" rows). The plan's linear-interpolated percentile also passes; the reviewed order statistics (3rd lowest, 3rd highest) match to the whole percent.

## Disagreements with the repo text

- The T110 rule is that layout explains the effect if kept is at most 50%, and rules it out if kept is at least 80% with last info under 0.5%. Read per text, Latin B (47%) literally explains and Italian A (109%) rules out. F107 logged "undecided" because one wrap per text cannot decide, which T116 then showed (Latin B ranges 39% to 161% over 20 wraps). I follow the logged call. The per-text literal outcomes are in `tables.md`.
- Under the committed loader the T110 single-wrap rows move a lot (Latin B 47% to 130%, Italian B 72% to 122%). The same moves are listed in T796's note on sibling tables. F107 and F113 labels are unchanged, but their quoted numbers belong to the old loader.
- Nothing else disagrees. The Voynich reference rows reproduce exactly.

## Unstated steps

The blind pass (from the reports alone, `blind.md`) matched the Voynich line and pair counts but not the wrapped counts, so the conventions below were taken from the reviewed code after the blind commit. Each one reproduced on the first run with no fitting. `unstated.csv` has the same table with the blind pass's guess beside each.

| Step | Convention taken from the reviewed code |
|---|---|
| Voynich source | `ZL3b-n.txt`; the research checkout's copy and `dl/ivtff/ZL3b-n.txt` have the same sha256 |
| Brace letters | deleted with the braces (logged era); kept in the committed loader |
| `[a:b]`, `<->` | first reading; `<->` is a word break |
| Words | fully `[a-z]+`; `@NNN;` words dropped; commas are breaks |
| Voynich unit, pages | EVA glyph tokens (`cth ckh cph cfh ch sh`, else one letter); pairs stay within a page (pairs = lines - pages) |
| Widths | glyphs per line, scaled by Bible mean word length over Voynich mean glyphs per word, floor 4 |
| Wrap | add words while letters fit; a word that overflows starts a new line; first word of a line is always placed |
| Wrapped pages | a new page begins at the first line break after 210 words (141 pairs lost per text) |
| Bible | `seg` elements in file order, unescaped, lowercased, NFC, runs of letters and marks (accents kept), first 30,000 words |
| Edge info | first/mid/last classes; lines under 3 words skipped |
| Kept | across excess over within excess; within sample of equal size from the same seed; 5 shuffles, seeds 0 to 4; none below 200 across pairs |
| Seeds | T110 seed 1 for wrap and sample; T116 seeds 0 to 19, sample seed = wrap seed |
| T116 percentiles | 3rd lowest and 3rd highest of 20 |

## How independent

The recount is my own stdlib script (`scripts/t1448_recount.py`, `t1448_compare.py`). It imports nothing from the repo and was run without the reviewed scripts. The plan and a blind pass were committed first; the reviewed scripts were read only after the blind commit (e72a7bd7) and never run. After reading, I adopted their conventions (table above), so the final recount is independent in code but not in design: it tests that the logged numbers follow from those conventions and that the reports' numbers are what they print. The brace-deletion rewrite comes from `scripts/t796_rerun.py`'s description of the pre-T155 loader (read, not run). The blind pass disagreed on wrapped line counts (5,899 / 4,713 / 3,971 / 3,190 against 4,486 / 4,504 / 3,422 / 3,428), so the reports alone do not fix the width scaling or the page cut.

## Files

- `plan.md`, `blind.md`, `blind.json`: plan and blind pass (committed before the reviewed code was read).
- `raw/discard/recount.json`, `raw/keep/recount.json`: every wrap seed's lines, pairs, first, last and kept.
- `checks.csv`, `tables.md`, `unstated.csv`, `run.log`.
- Run: about 17 s per reading, one process at below-normal priority, Python 3.10.0, `python3 -I -B scripts/t1448_recount.py ../../voynich-log/dl OUT [--set brace=keep]`, then `t1448_compare.py`.
