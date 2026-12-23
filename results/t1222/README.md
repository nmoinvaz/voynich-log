# T1222: independent recount of T576 (issue #825)

**Verdict: supported.** Every exact value T576 and F655 state for concentration, q share, edge excess (70 per-seed values, 14 medians) and the rank correlations is reproduced exactly, and the verdict rule gives refuted, as T576 says. One text slip: the "0.000015" gap between gamma1 and gamma2 is 0.0000144570, which rounds to 0.000014. It decides no rank.

Plan: [plan.md](plan.md) (committed at b5650612 before any count). Checks: [checks.csv](checks.csv), 217 rows, 216 match. Conventions: [unstated.csv](unstated.csv). Convention toggles: [toggles.csv](toggles.csv). Run output: [run/edge.csv](run/edge.csv), [run/summary.json](run/summary.json).

## Results

| Quantity | T576 | Recount | Match |
|---|---|---|---|
| Distinct first glyphs, six tables | 19 | 19 | yes |
| Concentration alpha, beta1, beta2, beta3, gamma1, gamma2 (6 decimals) | .329552, .360187, .434853, .339106, .427970, .427956 | same | yes |
| q count of 46 | 19, 3, 4, 3, 23, 2 | same | yes |
| B edge excess, r to alpha / beta1 / beta2 / beta3 / gamma1 / gamma2 | +.215 / +.235 / +.230 / +.218 / +.207 / +.255 | same | yes |
| B no y entry, A no y entry | +.125, +.071 | same | yes |
| 70 per-seed edge excess values (7 arms x B,A x seeds 860-864) | printed | same | 70 of 70 |
| 14 medians | printed | same | 14 of 14 |
| Spearman B, concentration / q share / tied gamma | +.14 / -.90 / +.29 | +.143 / -.899 / +.290 | yes |
| Spearman A, concentration / q share / tied gamma | +.09 / -.75 / +.23 | +.086 / -.754 / +.232 | yes |
| T571 y arms vs concentration (printed medians) | +.14 B, +.14 A | same | yes |
| No y entry as share of r2 | 53.1% B, 56.6% A | 53.1%, 56.6% | yes |
| Verdict rule on my rho_c (+.143 <= .2) | refuted | refuted | yes |
| gamma1 - gamma2 concentration | 0.000015 (prose) | 0.0000144570 | NO, text slip |
| Judged edge excess within 3 SE of my own independent draws | - | 70 of 70 | yes |

`gamma1 > gamma2` by unrounded concentration, so the untied order stands. Printed concentrations (0.427970, 0.427956) already differ by .000014.

The gap slip is at `results/t576/plan.md:33`, `results/t576/t576.md:97`, `scripts/t576_report.py:64` and `findings.csv:656`. It matches the same finding in #689 (T1086).

## What ran

| Step | Command | Exit |
|---|---|---|
| Recount, committed run | `python3 -I -B scripts/t1222_recount.py TABLES TEXTS results/t1222/run` | 0 |
| Recount, second run (scratch) | same, other output folder | 0 |
| Compare, both runs | `python3 -I -B scripts/t1222_compare.py WT RUN results/t1222` | 0 |
| Toggles | `python3 -I -B scripts/t1222_toggles.py TABLES TEXTS results/t1222` | 0 |

Each recount takes about 9 minutes, mostly the 10 x 20 own-draw shuffles per text. The two recount runs (`edge.csv`, `summary.json`) and the two `checks.csv` files are byte-identical. Python 3.10, one process at below-normal priority. Solver commit on main: 73d38a1c (not used).

Inputs: the table CSV is Greshko's `voynich_20261028/controls/references/naibbe_tables.csv` in the research checkout. The 70 texts are the `*.lines.jsonl` files at branch `agent/t576-open-concentration`, commit 66bb3c7 (main keeps B seed 860 only). Their line counts equal the layout files' line counts.

## Draw-based values

Edge excess subtracts the mean of 20 shuffles. I replayed `random.Random(0).sample` (gates.py's seed and reps) and the values match to the printed 3 decimals. As a check on the sampling error, I drew 10 blocks of 20 shuffles with seeds 1000-1009 per text. All 70 judged values lie within 3 of my own standard errors (worst 2.67). The toggles show the ranking does not depend on the seed or the number of shuffles.

## How independent

Independent: concentration and q share from the table file, the Spearman rho with average ranks, medians, the aggregation, the parsing of T576's printed numbers, the verdict rule, and the plan's tolerances (committed first).

Not independent:
- The definition of edge excess is absent from the permitted documents. I read `scripts/gates.py` and `t509_deck_fresh.gate_measures` for it, after the concentration pass and before the edge pass, then wrote my own implementation. It is not independent of T576 on that point.
- I read `t512_revised_tables.py` and `t461_naibbe_state.py` (neither is a T576 or T571 script) to find the table file and the glyph splitter. I did not read any T576 or T571 script before the counts. `scripts/t576_report.py:64` came up in a grep of the gap text.
- The concentration pass ran and matched before anything was committed. The edge pass was run after reading gates.py. No blind first pass of the edge definition was committed.
- The counts were first run (scratch) before the compare script had a `glyphs` entry; the committed runs are the two later ones.

Unstated-steps table: [unstated.csv](unstated.csv). Measured effects ([toggles.csv](toggles.csv)):

| Reading | B rho concentration | Order, high to low | Verdict |
|---|---:|---|---|
| As reviewed | +.143 | gamma2 > beta1 > beta2 > beta3 > alpha > gamma1 | refuted |
| Pairs across line breaks | +.086 | gamma2 > beta1 > beta2 > alpha > beta3 > gamma1 | refuted |
| Letters, not glyphs | +.143 | same as reviewed | refuted |
| Null seed 1 | +.143 | same | refuted |
| Null 200 shuffles | +.143 | same | refuted |
| No null, raw MI | +.143 | same | refuted |
| Concentration with suffix spellings | +.314 | - | undecided |
| Concentration by first letter | -.143 | - | refuted |

The verdict stays refuted under every reading of the edge excess. It would read undecided only if suffix spellings counted toward concentration, which the plan excludes.

## Not recounted

Voynich B and A edge excess (+.250, +.138; needs a transcription reader), the 12 T448 traits, traits missed, and reader recovery.

## A rank trap

The A medians printed to 3 decimals tie alpha and beta3 (.115 each). Ranking the printed values gives A rho +.12; the unrounded medians give +.09, the printed value. Compare ranks on unrounded values.
