# T1368: independent recount of T185 (herbal drift at quire boundaries)

Issue 971. Runner: surface-laptop-4, Python 3.10.0 standard library, one below-normal-priority process. Solver hash `73d38a1c` recorded; not used.

## Verdict

**Supported, under conventions fitted from the reviewed code.** The blind pass (all 95 herbal A pages: +0.0201; the 52 pages with 80 or more words: +0.0158) did not reproduce +0.0136. After adopting five conventions from t184_192.py, every deciding value matches. The committed loader (letters inside `{...}` kept) reproduces the logged values. The logged-era reading that deletes brace letters does not (+0.0119). F187 is not among the T796 findings logged before brace letters were kept.

| Value | Logged | Own, judged (20000 draws) | Tolerance | Verdict |
|---|---:|---:|---:|---|
| Pages | 51 | 51 | exact | pass |
| Quires | 9 | 9 | exact | pass |
| Different minus same quire JS (bits) | +0.0136 | +0.013579 (+0.0136) | rounds to printed | pass |
| Null mean | -0.0002 | -0.000459 (SD .00867, SE .000061) | .0025 | pass |
| p | 0.025 | 0.0201 (402 of 20000, (hits+1)/(n+1)) | .0448 | pass |
| Call: undecided, p above .01 | undecided | p 0.0201 above .01 | | pass |

Beside the judged run:

| Reading | Null mean | p |
|---|---:|---:|
| Replay of T185's draw stream (seed 8, 200 draws, shifts 1..n-1) | -0.000206 | 0.0249 (4 hits) |
| Exact null over all 50 nontrivial cyclic shifts | -0.000400 | 1 of 50 shifts at or above (0.0200) |
| Shifts 0..n-1 (identity allowed), 20000 draws | -0.000203 | 0.0373 |
| Labels shuffled across pages (negative control, 200) | -0.001175 | 17 of 200 at or above |

The replay is a fitted match to T185's seed, not independent confirmation. The judged null mean and p come from my own seed and 20000 draws, and they match within tolerance without the replay.

The negative control (shuffled quire labels) has mean -0.0012, SD .0105: it does not reproduce +0.0136.

Reading: the +0.0136 gap is 1.6 SD of the cyclic null (SD .0087). Only 50 distinct nontrivial shifts exist, so the exact p takes steps of .02: one shift reaches the observed value (p .02), none would give 0. The judged p of .0201 is that exact value, above the .01 bar.

## How independent

- Blind: written from the task row, F187 and the table in results/t184_192.md only; plan.md and the blind pass (`blind/`) were committed before the reviewed code was opened. The blind pass missed the observed value.
- Not independent: the five fitted conventions below, and the replay seed.
- Not done: no check of the page set against T185's page list (T185 prints only the count). Thresholds of 79 and 81 words give the same 51 pages.

## Unstated steps

Taken from t184_192.py (and t130_133.zl_lines, t177_183.voy_pages, t156_161.js) after the blind pass. Effect = the observed difference when only that step is changed. Full rows, with page-header file:line for selection changes, are in `unstated.csv` and `checks.csv`.

| Step | Convention taken (fitted) | Alternative | Pages | Observed | Matches +0.0136 |
|---|---|---|---:|---:|---|
| Page selection | $I=H, $L=A, 80 or more words | all 95 herbal A pages | 95 | +0.022573 | no |
| | | 100 or more words | 18 | +0.027580 | no |
| | | 79 or more / 81 or more | 51 | +0.013579 | yes |
| Loci | P loci only | all locus types | 51 | +0.013696 | no |
| Word filter | words matching `[a-z]+` | no filter | 51 | +0.013418 | no |
| Tag handling | `<...>` removed with no gap | removed tag splits a word | 51 | +0.013579 | yes |
| Gaps | `<->` is a word break, `,` splits | (not toggled) | | | |
| Readings | `[a:b]` takes the first reading | (not toggled) | | | |
| Braces | letters kept | letters deleted | 51 | +0.011919 | no |
| | | `{...}` dropped as a gap | 51 | +0.012657 | no |
| Page order | folio number, then page name | file order | 51 | +0.013579 | yes (same order here) |
| Distance weights | per-distance difference weighted by min(n_same, n_diff) | equal weight | 51 | +0.016109 | no |
| | | pair-weighted pooled means | 51 | +0.014653 | no |
| JS | log base 2, halved sum, no smoothing | natural log | 51 | +0.009412 | no |
| Shift set | 1..n-1 | 0..n-1 | 51 | +0.013579 | yes (null changes: p 0.0373) |
| p | (hits + 1) / (draws + 1), hits at or above | | | | |
| Null stream | `randrange(1, n)`; mine uses string seed `t1368:null` | seed 8 replay | | | |

Selection by words uses my own word count after the a-z filter. Pages with 75 to 85 words are listed in `summary.txt`; none has 79, 80 or 81 words, so the 80-word cut is not tight on this data.

## Files

- `plan.md`: frozen before any check. The plan listed the shift set as 0..n-1 and a 20000-draw null with seed `t1368:null`; the judged run takes 1..n-1 from the reviewed code (unstated step), and the 0..n-1 reading is reported beside it.
- `blind/`: the two blind readings.
- `checks.csv`: every judged value, the readings beside it and every failing toggle with its page-header file:line (`dl/ivtff/ZL3b-n.txt:LINE`). The brace, loci, filter, weight and log toggles change values, not page sets, so they have no case lines.
- `unstated.csv`, `summary.txt`.
- Scripts: `scripts/t1368_recount.py DL OUT [--set k=v]`, `scripts/t1368_compare.py DL OUT` (about 2 s). Two runs are byte-identical (cmp on checks.csv, unstated.csv, summary.txt).
