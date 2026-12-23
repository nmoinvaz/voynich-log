supported

# T1151: replay of T502

T502's script, unchanged, gives the logged numbers again. Full replay, 215 runs, one worker, about
18 minutes. Of 28 output files 26 are byte-identical to `results/t502/`. `t502.json` and `spread.json`
differ only in the last bits of five floats (at most 5.6e-17); no printed number changes.

## Compared (F622 and result files)

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Shared chart, B misses at fitted j_B, seeds 455-459 | 5 5 5 5 5 (of 12) | 5 5 5 5 5 | yes |
| Full chart, B misses at j_B .35 | 5 5 5 5 5 | 5 5 5 5 5 | yes |
| Fitted j_B, full to shared | .35 to .25 | .35 to .25 | yes |
| Shared chart, B edge excess at .25 (Voynich +.250) | +.225 | +.225 | yes |
| Full chart, B edge excess at .35 | +.233 | +.233 | yes |
| Shared-chart medians over five chart draws | 5-7 misses | 5-7 | yes |
| Cells where near, drift, types, word-pair MI, halves MI are missed by most seeds | all | 40 of 40 | yes |
| Control 1: A against T486, B against T500, byte for byte | 5/5, 5/5 | 5/5, 5/5 | yes |
| Control 2 coverage, control 3 legality (65 runs) | pass | pass | yes |
| `t502.md` (grid, traits, gates, chart table) | file | byte-identical | yes |
| `spread.md` (30 cells) | file | byte-identical | yes |
| 20 `.lines.jsonl` and `.layout.json` | files | byte-identical | yes |
| Logs and stderr (4 files) | files | byte-identical | yes |
| `t502.json`, `spread.json` | files | 3 and 2 floats differ in the last bits | values yes, bytes no |

The five floats: `voynich_gates.A.reset`, `curve.0.35.edges[2]`, `A.gate.reset` in `t502.json`;
`r2_full_0.40.edge`, `r2_shared_0.35.edge` in `spread.json`. The first gave the same replayed value
under hash seeds 0, 1 and 2, so hash order does not explain it there. T502 ran on a Linux sprite and
this replay on macOS arm64; a math library difference is the likely cause, not tested.

Vocabulary drift (not decisive by the plan) also printed the same: rho -0.01, p 0.542.

## Wording notes (same in the original data, not replay differences)

- "word-pair MI fail[s] at every chart, j and head list tried" holds by majority of seeds, not every
  seed: it is missed by 4 of 5 at r2 shared j .40 and 3 of 5 at r4 shared j .60.
- "the shared-head chart does no better" holds for each chart's best j. At a given j it has fewer
  misses in three cells: r1 .30 (5 vs 6), r3 .40 (5 vs 7), r5 .40 (5 vs 6).

## Commands

As in `plan.md`; `$S` is a scratch folder outside the repository.

| Command | Exit |
|---|---:|
| `t1151_one_worker.py t502_shared_heads.py ~/Source/voynich-research DL/bible $S/work DL $S/res/t502` | 0 |
| the same with `spread` | 0 |
| `t1151_compare.py <worktree> $S/res/t502` | 1 (two files not identical) |

`scripts/t1151_one_worker.py` is a copy of T1069's wrapper that holds the pool of 4 to one worker.
No script was patched. Replayed files up to 100 kB are in `replay/t502/`; hashes of all 28 are in
`replay/texts.sha256`, and the file-by-file result is in `replay/compare.txt`.
