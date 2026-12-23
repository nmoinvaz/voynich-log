# T1376: independent recount of T158 (issue #979)

## Verdict: supported

Under the reviewed code's conventions, my recount matches every logged value in the T158 table: word counts, means, differences (to the full printed float) and the p floor. The calls follow: A +0.27 stays under the 0.3 bar, B +0.38 passes it, the padded Latin control passes.
The blind pass built from the T158 text alone did not match (8 of 24 checks). Five steps the text leaves unstated decide the numbers, and they are listed below.

The committed loader reproduces the logged table by itself (`reviewed_t158.txt`, byte for byte). The logged-era reading (letters inside `{...}` deleted) does not: it gives A +0.2493 and fails 11 checks, so there is no loader split here.

## Results (adopted conventions, 1,000 draws)

| Row | First-line words | Mean | Lines 2+ | Mean | Difference | Hits of 1,000 | p | Null mean | Null SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Latin, first line padded | 10,493 | 6.45 | 41,972 | 5.43 | +1.0182264366720670 | 0 | 0.000999 | -0.0004 | 0.0280 |
| Voynich A | 1,656 | 4.29 | 7,981 | 4.02 | +0.2722907878433502 | 0 | 0.000999 | +0.0128 | 0.0443 |
| Voynich B | 4,267 | 4.87 | 16,250 | 4.48 | +0.3828238611166195 | 0 | 0.000999 | +0.0800 | 0.0302 |

Logged differences: 1.0182264366720677, 0.2722907878433505, 0.3828238611166199 (last digits differ by float summation order only; checked to 1e-12).
Paragraphs used: A 234, B 477 (two lines or more), Latin 1,499.

## Acceptance

| Criterion | Result |
|---|---|
| plan.md committed before any check | yes, commit 04dad61e |
| checks.csv with every failing case as file:line | yes; adopted set 24 of 24 pass, no failing case; the blind set lists its 16 failing cases (rows of `results/t156_161.md:31-33`) |
| README with verdict and unstated-steps table | this file |
| Two runs byte-identical | yes: recount.json, checks.csv, unstated.csv, seeds.csv and stdout compared with `cmp` |
| Tolerance per draw-based value | p: target at the floor, pooled SE rule from the issue, tolerance 0.0045 at 0 own hits; own p equals the floor, so it matches. 20 other seeds and the reviewed `random.Random(9)` replay also hit 0 of 1,000 in every row |

Deciding rows: the word counts, means, differences and p of A, B and the control, plus the three calls. Negative control: reading `<->` as no gap (the blind reading) fails 12 checks, so the checks can fail.

## Unstated steps

The T158 text and task row do not state these. Each was fixed from the reviewed code after my blind pass was committed (`results/t1376/blind/`). The table gives what happens when a single step is flipped back from the adopted reading.

| # | Step | Adopted (reviewed code) | If flipped | Effect | Source |
|---|---|---|---|---|---|
| 1 | `<->` between words | Splits words (a gap) | Joins them | A first/rest words 1,561 / 7,554, means 4.54 / 4.24, diff +0.2970; B diff +0.3730; 12 checks fail | `t130_133.py:17` |
| 2 | Words holding `@NNN;` units | Dropped (only a-z words kept) | Kept | A 1,688 / 8,016, diff +0.2845; B 4,286 / 16,275; 9 fail | `t130_133.py:20` |
| 3 | One-line paragraphs | Dropped before both counts | Kept | B first-line words 4,280 (A has none); 3 fail | `t156_161.py:89` |
| 4 | A locus marker `@` | Starts a paragraph, with `<%>` and a page change | Only `<%>` and page change | B 4,273 / 16,257; 3 fail | `t130_133.py:18` |
| 5 | Latin construction | First 60,000 words split at every non-letter, 5 lines of 8 words per paragraph, paragraphs = `len(range(0, n - 40, 40))` = 1,499, padding adds 1 glyph to every first-line word | Paragraphs = floor(n / 40) = 1,500 | 10,500 / 42,000, diff +1.0190; 3 fail | `t156_161.py:21-23,86` |
| 6 | Glyph | EVA token (`ch sh cth ckh cph cfh` one glyph) | One per character | A diff +0.3969 (passes the 0.3 bar), B +0.4404; 9 fail | `vx.glyphs`, `song_check.TOK` |
| 7 | `{...}` letters | Kept (committed loader) | Deleted (logged-era reading) | A +0.2493, B +0.3755; 11 fail | `t130_133.py:19` |
| 8 | Page filter | `f<n>[rv]<n>?` only | All pages | B 4,276 / 16,267; 3 fail | `t130_133.py:13` |
| 9 | Word filter | a-z only after the steps above | Keep `?`, `'` and other words | A 1,671 / 8,040; 7 fail | `t130_133.py:20` |
| 10 | Null draw | One uniform line per paragraph; the real first line stays in "lines 2+" when not drawn | Draw among lines 2+ only | No change in counts; hits 0/0/0 | `t156_161.py:93-95` |
| 11 | Null seed | Own seeds; reviewed code uses `random.Random(9).randrange` | Replayed | hits 0 in every row under both | `t156_161.py:93` |
| 12 | p | (1 + hits) / 1,001, hits count draws with difference at or above the observed one | | floor 0.000999 | `t156_161.py:96` |
| 13 | Latin `8-word lines`, `5 lines` | Fitted from the logged counts (10,493 = 1,499 x 7, 41,972 = 1,499 x 28); 8-word lines are named in T159 only | | | `t156_161.py:21` |
| 14 | Python version | 3.10.0 (stdlib); sums as exact Fractions, floats only for the null | | none | |

Steps 3, 4 and 8 change B only; A has no one-line paragraph and no `@`-marked line inside a paragraph.
No single flip moves A across the 0.3 bar except the glyph unit (step 6): A passes the bar if glyphs are counted per character. The A call "just under the bar" therefore depends on the token reading, which T158's text names only as "glyphs".

## Blind pass (before reading the reviewed code)

`results/t1376/blind/` holds the first pass, committed before I opened `scripts/t156_161.py`. It used steps 1, 2, 3 and 4 the other way round (no gap, `@NNN;` words kept, one-line paragraphs kept, only `<%>` and page change start a paragraph) and counted 59,999 whitespace-split Latin words.
Its Latin reader had a regex slip of mine (`<seg[^>]*>` also matched `<segmentation>` in the file header). The fix is in the final script. The slip changed the Latin means (6.43 / 5.42, difference +1.01) but not the counts.
Blind results: Latin 10,493 / 6.43 / 41,972 / 5.42 / +1.01; A 1,593 / 4.55 / 7,589 / 4.24 / +0.31; B 4,257 / 4.91 / 16,103 / 4.53 / +0.38. A's blind difference would have passed the 0.3 bar.

## How independent

- Read before the blind pass: issue body, the T158 section of `results/t156_161.md`, the T158 task row, F160, the closing comment of #954 (T1351) and my own notes on the same ZL3b reader family. The notes gave me tag removal and the word filter; that is not independent of earlier recounts of T159 to T168.
- Not read before the blind pass was committed: `t156_161.py` and its imports.
- Read after: `t156_161.py`, `t130_133.py`, `vx.py`, `slot_types.py`. Steps 1 to 5 and 13 are fitted from them, so they are the reviewed code's conventions, not independent confirmation.
- No reviewed script was imported by `t1376_recount.py` or `t1376_compare.py`; `reviewed_t158.txt` came from running the committed T158 function once, afterwards.

## Files

| File | What |
|---|---|
| `plan.md` | frozen plan with the tolerances |
| `blind/` | first pass (`recount.json`, `stdout.txt`) |
| `checks.csv` | adopted, blind and negative-control checks |
| `unstated.csv` | one row per flipped step |
| `seeds.csv` | hits and null mean per draw seed |
| `recount.json`, `compare_stdout.txt` | the adopted run |
| `reviewed_t158.txt` | the committed T158 function's table |
| `scripts/t1376_recount.py DL OUT [--set k=v]`, `scripts/t1376_compare.py DL OUT` | scripts, about 2 min with all toggles |

Run: `python3 -I -B scripts/t1376_compare.py ../../voynich-log/dl results/t1376`
