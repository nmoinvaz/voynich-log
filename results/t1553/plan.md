## T1553 plan: recount of T285 (mixing rate between previous page and master list)

Written before any count. Read so far: results/t285.md, results/t284.md, results/t280.md, the T285, T284 and T280 rows, F282, F286 (seen in the same search), F287, issue #1156, and the shared code (S79 fabriquer*.py, batterie.py, commun.py loader, REGLAGES3.json, INTERVALLES2.json, mx.py, t275_scalefree.py, t280_s79_pages.py, and the measure functions they call: vx.glyphs, t255 over_all, t253 features). Not read: t285_mix.py, any t284 or t283 script, report or row, any T285 log. No earlier memory of T285's code.

### What is counted

1. Voynich B and Voynich B with shuffled page order (shuffle seed 3), through t280 `row`.
2. For v in {.3, .5, .7, .8, .9, .95} and seeds 11 to 18: one generated text, measured by `row`. Seed 11 is the sweep. Seeds 12 to 18 give the spread; seeds 12 to 14 at v* are the test.
3. At v*, seeds 12 to 14: S79 misses (batterie `mesurer`, plus mots_existants and formes_existantes, `note` against INTERVALLES2 B).

### Parse and build steps

1. Voynich pages: `batterie.voynich("ZL", "B")` from the research checkout (commit 816e49d), ZL3b-n.txt sha256 bf5b6d4a...cafc, the same file as dl/ivtff.
2. Layout and master list: `fabriquer2.section("B", 420)`.
3. Scribe: `fabriquer.fabriquer` with its own `retoucher` (the 43 local swaps; fabriquer3 is not imported, since importing it replaces `retoucher`), REGLAGES3.json.
4. The only change: the fallback line `src = r.choices(mots_r, poids)[0]`. It is replaced in the function's own source at run time; the file is not edited.
5. Measures: t280 `row` on the generated pages. Words split by `vx.glyphs`.

### Steps the report and rows leave open (my convention before reading the code)

| # | Open step | Convention here |
|---:|---|---|
| U1 | What "previous page" is | the previous generated page |
| U2 | How a word is drawn from it | uniform over its word tokens |
| U3 | First page, with no previous page | master list, and no draw for v |
| U4 | Random stream for the v draw | the scribe's own generator; one `random()` when a previous page exists, then `choice` or `choices` |
| U5 | "D within 0.10 in >= 2/3 seeds" | a seed counts when all of D(24), D(384), D(6144) are within 0.10, unrounded |
| U6 | Which Voynich value v* and the test compare to | the recount's own unrounded values |
| U7 | Which seeds' misses the finding lists | test seeds at v* |

After my counts are committed and pushed I read T285's code. Where it took one of these steps (or one not listed) differently, I list it in unstated.csv, rerun under its convention, report both, and judge under its convention.

### Tolerances

h is half the last digit printed in results/t285.md (.005 for style and D and rise, .5 for miss counts). F287's shorter figures are checked as roundings of results/t285.md.

| Rows | Tolerance on the difference |
|---|---|
| Voynich and shuffled rows (no draw from the scribe) | exact at every printed digit |
| Control outcome, v*, final call | exact; T285's rule allows no grid step |
| Sweep values, seed 11 | 4 x sqrt(2) x s_v + h, s_v = sample SD over my seeds 11 to 18 at that v (T285 ran one seed per v, so it has no spread of its own) |
| Test values per seed, their min and max, misses | 4 x sqrt(sT^2 + sO^2) + h, sT and sO = sample SD over seeds 12 to 14 in T285 and in the recount |
| Counts "1/3" and "0/3" | pooled share rule: pbar = (hits_T + hits_O + 1) / 8, SE = sqrt(pbar (1 - pbar) / 3) each, 4 x sqrt(2) x SE + 1/6 |

No printed value depends on set or dict order by reading of the code. The two runs use randomized hash seeds, so `cmp` tests this.

### Deciding rows

- Voynich style 5.71, D(384) 1.43, D(6144) 1.69, rise +.25, shuffled rise +.05.
- Control PASS.
- Sweep page style and rise at each of the six v (12 values).
- v* = 0.9.
- Test page style and rise per seed (6 values).
- Ranges in F287: D(6144) 1.67 to 1.80, D(384) 1.31 to 1.34, rise .34 to .46, style 5.47 to 6.83, misses 9 to 11; misses per seed 9, 11, 10.
- Counts: rise 1/3, curve 0/3. With three seeds these tolerances admit any count, so what binds is the call: supported needs both counts >= 2/3. T285's call is "not supported".

Reported, not deciding: the rest of the table in results/t285.md (share > 2, medians, D at other separations), test means, and the directions F287 words ("too little within a page", "too much between pages").

### Verdict

Supported if every deciding row passes, and the control and the call follow. Refuted if one fails, with the case. Undecided if a check cannot run.

### Run

python3.14 -I -B, standard library, one process, nice -n 10. 48 generated texts; one seed is timed first, and the estimate reported if it passes 2 hours. Two full runs, compared with `cmp`.
