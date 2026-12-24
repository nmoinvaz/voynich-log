# T1725: independent recount of T966 (two-pass letter scramble, one-edit trait)

Issue #1331. Review only; no commit or push was possible from this sprite (no credentials).
`plan.md` was written before any scrambled-text value was computed (sha256 in `plan.sha256`, 2026-12-24 01:11 UTC).
One plan edit was made after the first gate run, before any scrambled arm was scored (unstated step 14, word cap); it is labeled in the plan.

## Verdict: supported, with one call inside draw noise

All 24 controls and gate checks pass (`controls.csv`). All 69 deciding rows pass (`blind.csv`, `checks.csv`).

One call only follows through the plan's draw-noise clause. T966 has sort+disk meeting one-edit in 2 of 3 Bibles.
My draws give 1: Latin A has 7 of 10 seeds in band, and the cell rule needs 8; T966 has 9.
The difference of 2 is inside the count tolerance (8.0). A 100-seed run (exploratory) puts the share in band at .87 for that cell,
so the cell matches in about 87% of 10-seed draws. The sort+disk call is draw-fragile in either run; T966 called it "barely".

| Claim in F1096 | Recount | Judged |
|---|---|---|
| sort+swap meets one-edit in 3 of 3 Bibles | 3 of 3, new trait `oneedit` | match |
| sort+disk meets it in 2 of 3 | 1 of 3 (German; Latin A 7 of 10 in band) | within draw noise, flagged |
| neither pass alone nor plain meets it | line sort 1, page swap 1, page disk 0, plain 0 Bibles | match |
| no two-pass arm misses fewer core traits than plain in both layouts | none of 7 does | match |
| median core missed of 9, plain A / B | 6 / 7 | match |
| line full meets one-edit in all 6 cells, 89.6 to 92.7 | all 6 at 10 of 10; medians 89.6 to 92.7 | match |
| Timm one-edit 97.3 in both layouts | 97.30 / 97.30 | match |

## Median one-edit % (seeds of 10 in band): own / T966

| Arm | Latin A | Latin B | Italian A | Italian B | German A | German B |
|---|---:|---:|---:|---:|---:|---:|
| plain | 58.6 (0) / 58.6 (0) | 58.2 (0) / 58.2 (0) | 57.7 (0) / 57.7 (0) | 58.9 (0) / 58.9 (0) | 64.8 (0) / 64.8 (0) | 71.3 (0) / 71.3 (0) |
| line sort | 78.5 (10) / 78.1 (10) | 74.1 (4) / 74.8 (5) | 75.5 (9) / 75.5 (7) | 68.5 (0) / 68.4 (0) | 81.3 (10) / 81.9 (10) | 78.8 (10) / 79.1 (10) |
| page swap | 71.7 (0) / 72.0 (0) | 73.0 (1) / 72.4 (0) | 74.0 (1) / 73.7 (3) | 75.7 (8) / 76.5 (9) | 79.9 (10) / 79.9 (10) | 83.5 (10) / 83.1 (10) |
| page disk | 56.4 (0) / 56.9 (0) | 54.7 (0) / 55.1 (0) | 58.2 (0) / 57.4 (0) | 57.7 (0) / 58.0 (0) | 64.6 (0) / 64.9 (0) | 71.8 (0) / 72.6 (0) |
| line full | 89.6 (10) / 89.8 (10) | 92.7 (10) / 92.7 (10) | 92.0 (10) / 91.6 (10) | 89.6 (10) / 89.6 (10) | 91.3 (10) / 91.4 (10) | 90.1 (10) / 90.8 (10) |
| sort+swap | 80.7 (10) / 80.9 (10) | 81.6 (10) / 83.5 (10) | 82.7 (10) / 82.4 (10) | 80.9 (10) / 81.6 (10) | 89.0 (10) / 89.1 (10) | 88.1 (10) / 88.7 (10) |
| sort+disk | 76.5 (7) / 76.3 (9) | 76.9 (10) / 76.5 (10) | 75.9 (7) / 75.5 (7) | 72.3 (0) / 72.0 (0) | 84.1 (10) / 85.0 (10) | 82.4 (10) / 81.0 (10) |

Plain and Timm are deterministic and match to the printed digit. Every draw-based median is inside its tolerance
(4 standard errors of the difference plus half a digit; tolerances in `blind.csv`).

## Core missed of 9 (median over 3 Bibles x 10 seeds), A / B: own, T966

disk+swap 6/6 (6/7), disk+disk 8/8 (8/8), disk+sort 8/9 (8/9), sort+swap 7/6 (7/6), sort+disk 8/8 (8/8),
turn+swap 7/7 (7/7), turn+disk 9/9 (9/9), plain 6/7 (6/7). All inside tolerance (rows marked `info` in `blind.csv`).
T966's table is reproduced by the pooled 30-value median for 7 of 7 arms from its own rows, so that convention is used.

## Controls (`controls.csv`, run before any arm was scored)

| Control | Result |
|---|---|
| Words per layout equal T963's gate line (Latin, Italian, German A 11194, B 22996; Timm 10777, 10495) | pass |
| Own wrap equals `scorecard.wrap_into` on all 8 texts | pass |
| One-edit equals a brute-force count on Latin A; planted toy (4 of 7) | pass |
| One-edit on Voynich A, B equals published .9989, .9972 | pass |
| Full line key plus page key equals composed line key | 120 of 120 |
| Line turn then page sort equals page sort | 60 of 60 |
| Fixed key scores identically to plain on all 13 traits | 60 of 60 |
| First-line gain, line-final shortening, last-line fill equal plain in every arm | 720 of 720 |
| Positive: Timm calls a new trait against plain | `oneedit` |
| Negative: fixed key calls no new trait | none |

## Unstated steps (plan defects; judged under the reviewed convention)

Read from shared code before counting, then confirmed against `scripts/t966_scramble.py` after `blind.csv` was saved.

| # | Step | Taken | T966 code |
|---|---|---|---|
| 1 | Bible word unit, letters inside `{..}` | letters L/M, lower-cased, NFC; braces kept | same loader; German has 4 of 31,102 segs with braces, Latin and Italian none, so the old and committed loaders give the same values here |
| 2 | Stream cap | stop at first seg end after 60,000 words; alphabet = letters of that stream | same |
| 3 | Glyph units, Voynich parse (cth, ckh, `[a:b]`, `{..}`, commas, `<->`, `<~>`, fRos) | `zl_lines` / `song_check.TOK` as `scorecard.structure` | same |
| 4 | Key draw order | own `Random('1725:...')`, same law | different draws, same law; this is why values are judged by tolerance |
| 5 | sort per line (page) uses a fresh random order; fixed sort one order | as plan | same |
| 6 | Alphabet draws, swap, turn, full, disk | as plan | same |
| 7 | Median of core misses | pooled over 30 | same (reproduces 7 of 7 arms) |
| 8 | Drift | rebuilt (fsum, midranks, all-tied rho 0), equal-page cut from `scorecard.equal_pages`, 200 reps `Random(6)` | same rule; only its yes or no is used |
| 9 | Sampling seed order inside `traits` (edge, reset, wordmi, near share one `Random(seed)`) | same order | same |
| 10 | "Meets a trait": 8 of 10 seeds, both layouts, 2 of 3 Bibles; R and reset miss if edge excess < .02 | as plan | same |

Not rebuilt (taken from `scripts/scorecard.py`, shared T209 code, because the reports do not define them): `structure`,
`skeleton`, `edge`, `within`, `reset`, `word_mi`, `near`, `halves`, `equal_pages`, `FLOOR`, `linestart`, `firstline`,
`shorten`, `fill`, and the published Voynich targets. Rebuilt: loader, layout wrap, all passes and keys, one-edit, drift, band test, cell and arm rules.
So the independence covers the scramble, the layout and one-edit; the other 8 core traits are the shared scorer.

## Not covered

- New traits were searched over all 13, but singles (line disk, page sort, line turn) were not scored,
  so for sort+disk-style arms other than sort+swap and sort+disk the new-trait test used plain only (none found).
- The "end lock" and h2 beside-columns and T966's exploratory 24 and 26% bands were not recounted.
- Hash seeds: run 1 (random seed) and run 2 (`PYTHONHASHSEED=0`) are byte-identical in all csv files; Latin A plain and fixed key
  rows are identical under hash seeds 0 to 4 (`hash1/` to `hash4/`).

## Commands and exit codes

All from the research archive root, Python 3.13 (paths below are relative to the worktree root), standard library only.

```
scripts/t1725_run.sh . results/t1725/run2 0    # gate x4 shards, arms x6 shards, report; exit 0 on every shard and the report
python3 -B scripts/t1725_extra.py . dl/bible scripts dl results/t1725/run1/rep extra   # exploratory, exit 0
PYTHONHASHSEED=h python3 -B scripts/t1725_recount.py . dl/bible scripts dl results/t1725/hashh gate 0 8   # h=1..4, exit 0
```
Run 1 used the same commands with `-I` and a random hash seed. Each full run took about 12 minutes on 4 processes at `nice -n 10`.

## Files

`plan.md`, `plan.sha256`, `controls.csv`, `blind.csv` (every deciding row: own, target, tolerance, result), `checks.csv`,
`own_counts.csv` (saved before T966's per-seed spread was read), `verdict.txt`, `extra_100_seeds.csv` (exploratory),
`run1/`, `run2/` (raw per-seed rows), `hash1/` to `hash4/` (logs; hash1 keeps rows).
Scripts: `scripts/t1725_recount.py`, `t1725_report.py`, `t1725_extra.py`, `t1725_run.sh`.
