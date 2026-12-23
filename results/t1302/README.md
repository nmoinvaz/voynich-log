## T1302: independent recount of T586

Issue #905. Plan: `plan.md`. Every comparison: `checks.csv`.

### Verdict: supported

All 51 deciding values match under the reviewed code's convention. Over everything compared, 413 of
414 match. No deciding check was left unrun.

| Value | T586 A / B | Recount A / B |
|---|---|---|
| same-page pairs | 1443 / 2384 | 1443 / 2384 |
| opening MI z, same-glyph removed | 8.5 / 14.4 | 8.66 / 14.53 |
| MI z, later line to later line | 13.9 / 8.2 | 13.91 / 8.41 |
| MI z, line 1 to line 2 | 0.8 / 0.4 | 0.86 / 0.36 |
| MI z, across a paragraph start | 0.8 / 1.0 | 0.84 / 0.99 |
| MI z, last glyph to next opening, inside | -1.5 / -0.9 | -1.50 / -0.87 |
| gallows over gallows O/E | 0.30 / 0.55 | 0.304 / 0.553 |
| top ten share of positive excess | 0.56 / 0.54 | 0.561 / 0.545 |
| same, shuffled 95th percentile | 0.47 / 0.45 | 0.461 / 0.459 |
| top successor share, data | 0.27 / 0.21 | 0.27 / 0.21 |
| top successor share, null mean | 0.20 / 0.18 | 0.200 / 0.182 |
| planted habit found of 20 | 18 / 20 | 17.95 / 20 |

The five named cells have the same counts and matching O/E: A o>q and q>ch, B d>q, q>ch and q>sh.
Their reverse cells are 1.05 to 1.15, except sh>q at 1.36 (15 observed, 11.0 expected, z 1.4).

The one mismatch does not decide. `results/t586/t586.md:94` lists A y>o among the cells with
|z| >= 4, at z 4.0. The recount gets z 3.88. That is inside the value's tolerance but under the
listing threshold.

### Blind first pass

`first.json` and `grid.csv` were pushed before any T586 script was opened. The first pass matched the
A pair count (1443) but not B (2395 against 2384). The rosette page accounts for 10 pairs. The one B
line with no a-z word accounts for the other.

The current script with no switches gives the same 3763 values as `first.json`.

### Unstated steps

`unstated.csv` holds each step with every failing deciding check. Each step was reverted alone, with
the others kept at the reviewed convention. "Exact values" are the rows of `checks.csv` with no
tolerance.

| Step | Reviewed code | Where | Exact values changed | Deciding checks failing |
|---|---|---|---:|---:|
| rosette page `fRos` | left out by the page-name pattern | `scripts/t130_133.py:13,15` | 29 | 3 |
| `<~>` | removed, no word break | `scripts/t130_133.py:19` | 0 | 0 |
| paragraph start | `<%>` or an `@` locus | `scripts/t130_133.py:18` | 14 | 2 |
| words | only a-z tokens count | `scripts/t130_133.py:20` | 59 | 31 |
| planted share | top ten's, not the five planted cells' | `scripts/t586_openings.py:205` | 0 | 0 |

The word rule carries the most weight. It drops words with `?`, `'` or `@nnn;`, so the line's opening
or closing glyph comes from another word (`dropped.csv`):

| Lines | A | B |
|---|---:|---:|
| running lines | 1557 | 2467 |
| opening glyph changed | 34 | 24 |
| closing glyph changed | 14 | 30 |

The planted-share reading changes nothing: `no_topshare.json` is byte-identical to `reviewed.json`.

### Text slips

- `results/t586/plan.md:24` says the opening is the first glyph of the first word. The code takes the
  first word made only of a-z (`scripts/t130_133.py:20`).
- `findings.csv:686` (F685) sets .56/.54 "against shuffled .47/.45". The latter are the 95th
  percentiles of 200 shuffled datasets (`results/t586/t586.md:76`), not typical shuffled values.

### Commands

Run from the repo root on a Mac mini with `python3.14 -I -B`, standard library, one process at
`nice -n 10`. The issue names surface-laptop-4 and Python 3.10; the coordinator moved the run.
`DL` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `scripts/t1302_recount.py grid DL results/t1302/grid.csv` (blind, commit 8423f450) | 0 |
| `scripts/t1302_recount.py run DL results/t1302/first.json` (blind, commit 8423f450) | 0 |
| `scripts/t1302_run.sh DL results/t1302` | 0 |
| `scripts/t1302_run.sh DL OUT2` (second run) | 0 |
| `cmp` of the 10 outputs in `OUT2` against `results/t1302`, and of the two run logs | 0 |

The data file `dl/ivtff/ZL3b-n.txt` has sha256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`. It is byte-identical to the copy
T586's code reads.

### Independence and limits

- Before the counts were pushed, only `results/t586/plan.md`, `t586.md`, `controls.md` and F685 were
  read. A search for `F685` also printed rows F319, F320, F321, F699, F710, F713, F714 and F1363.
  F1363 names parse steps of T658; the first pass did not take its `?` rule. I hold no memory of
  T586's code.
- Null: within-page line shuffle, 20,000 draws with `random.Random`, against T586's 2,000 with numpy.
  Tolerances are 3 Monte Carlo standard errors at T586's draw count, fixed in `plan.md`.
- T586's shuffle calibration counts were not recomputed; F685 cites none of them.
- The "equal to 1e-15" repro concerns the coordinator's rerun and was not checked.
