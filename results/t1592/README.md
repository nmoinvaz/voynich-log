# T1592: independent recount of T378

**Verdict: supported.** All 54 deciding checks and all 668 other checks in `checks.csv` pass, under T378's conventions for the steps its reports leave open.

**Read this with the ZL call.** ZL's "supported: k/t" depends on the one plant draw T378 made. Under 19 of my 20 other seeds ZL has no free-variant candidate. F387's overall call (undecided) rests on that ZL half.

| ZL3b-n | T378 seed 378 | seeds 0 to 19 |
|---|---:|---:|
| Planted u/V residual | .0929 | .0954 to .1069 |
| Residual bar (half of planted) | .046 | .048 to .053 |
| k/t residual | .048 | .048 (no plant in it) |
| k/t is a candidate | yes | 1 of 20 |

The z bar is not the problem: k/t has 7.9 against 6.9. The residual bar is, and seed 378 gave a planted residual below all 20 others. The issue judges a one-draw gate within 4 standard errors, so 1/20 against 1/1 passes (difference .95, tolerance 1.38). With one target draw that test has almost no power. IT2a has no candidate under any seed.

## Values

| Value | T378 | recount |
|---|---:|---:|
| ZL A+B minimal pairs | 2586 | 2586 |
| ZL k/t residual, pairs, z | +.048, 128, 7.9 | +.048, 128, 7.9 |
| ZL l/r residual, pairs, z | +.035, 117, 5.5 | +.035, 117, 5.5 |
| ZL ch/sh residual, pairs, z | +.035, 101, 5.1 | +.035, 101, 5.1 |
| ZL ckh/cth residual, pairs, z | +.067, 18, 4.2 | +.067, 18, 4.2 |
| IT2a k/t residual, pairs, z | +.038, 130, 6.3 | +.038, 130, 6.3 |
| z bar, ZL / IT2a | 6.9 / 7.2 | 6.9 / 7.2 |

Every cell of both report tables matches, including the order of the top eight rows. Planted rows match twice: exactly with seed 378, and within tolerance against seeds 0 to 19.

## Steps the reports left open

Effects are of my plan's choice against the code's, one step at a time. Full values are in `unstated.csv`.

| Step | T378's code | Effect of my choice |
|---|---|---|
| Lines used | only pages with language A or B, Latin too | ZL Latin pairs 454 -> 458, plain top z 4.9 -> 5.5 |
| Page names | `f<number>` only, so no fRos | ZL A+B pairs 2586 -> 2592 |
| `<~>` | deleted, joins words | planted z only |
| Odd characters | word dropped | plain and planted z, by up to .4 |
| `<->` gap | no neighbor counted across it | IT2a k/t z 6.3 -> 6.4 |
| Frequency bin | rounded log2 | ZL k/t z 7.9 -> 8.4, IT2a 6.3 -> 6.7 |
| Latin letters | accents off, w->uu, j->i, k->c | none in the headline values |
| Plant | one draw, seed 378 | see above |

Under my plan's conventions alone (`counts_*.csv`, pushed before I read any code) the exact values do not match: ZL A+B 2592 pairs, k/t z 8.3; IT2a k/t z 6.7. There, k/t is a ZL candidate under 5 of 20 seeds and an IT2a candidate under none.

The loader is the committed one. `t328_gap_junction.lines` has not changed since before T378 ran, so no older loader was needed. No value depends on set order: neither script nor T378's scoring iterates a set, and two runs with separate hash seeds are identical.

## Text slips

- `findings.csv:388`: "l/r ... almost all word-final, -ol/-or". In ZL A+B, 87 of 117 pairs differ in the last glyph, and 50 of 117 are -ol/-or. The same row's caveats already correct the first part.
- `findings.csv:388`: "clears the free-variant bar only in ZL (z 7.9 vs 6.9)" is true of seed 378. It does not say that the margin is the residual, .048 against .046, or that it turns on the plant draw.

## Commands

Run from the worktree root with `bash scripts/t1592_run.sh`. Exit codes are in `run.log`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1592_count.py ~/Source/voynich-log/dl results/t1592` (twice) | 0, 0 |
| `python3.14 -I -B scripts/t1592_recount.py . ~/Source/voynich-log/dl results/t1592` (twice) | 0, 0 |
| `cmp` of the six CSV files between the two runs | 0 each |

`scripts/t1592_planrule.awk` applies the rule to my plan-convention counts. Its two lines end `run.log`.

## Independence

- `t1592_count.py` and `counts_*.csv` were pushed before I opened any T378 code, and are unchanged since.
- Before that I read `results/t378/`, the T378 row and F387. One grep also printed the T376 row, F384, F390 and the start of F1336, which reports that a T378 replay matched.
- Headers printed with the issue's command: `t378_allographs.py`, `t376_display_forms.py`, `vx.py`. Each gave its module docstring only.
- After the push I read `t378_allographs.py`, `vx.py` and the imported loaders in `t227_228.py`, `t231_naibbe_hybrid.py`, `t328_gap_junction.py`, `t356_vertical_word.py` and `song_check.py`.
- Earlier tasks of this runner had read `vx.py`, `mx.py`, `scorecard.py` and `t130_133.py`, which T378 imports or mirrors. I did not recall T378's code.
- The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini with Python 3.14, as assigned.
