# supported: T383 reproduces (T1016)

All 40 script-written files in `results/t383/` replay byte for byte. The five hand-written verdicts
(`t383[a-e].md`) have no script; their numbers were checked by reading them against the replayed files.

Scope: full replay, all 17 runs, both transcriptions, committed seeds and default permutation counts.

## Commands

From the worktree root, ledger at 225930e2, research checkout at 816e49d8, numpy the only extra package,
one process at `nice -n 10`, `OMP_NUM_THREADS=1`. The old scripts are unchanged; `scripts/t1016_run.sh`
only calls them.

| Command | Exit | Note |
|---|---:|---|
| `gtimeout 3000 bash scripts/t1016_run.sh` | 124 | time cap hit during the IT2a context run; finished runs kept |
| `gtimeout 6h bash scripts/t1016_run.sh` | 0 | skips runs already at exit 0 |

Per-run exit codes and seconds are in `replay/exits.txt` (17 runs, all exit 0).

The plan expected 40 minutes. Load from other work on the Mac (averages of 200 to 430) stretched the
wall time past the first cap. The second invocation reruns only unfinished scripts.

Data SHA-256 prefixes: ZL3b-n `bf5b6d4ac1e3a51b`, IT2a-n `7f27a8b0feed8f6d`.

## Files

| Replayed files | Count | Byte-identical |
|---|---:|---:|
| `.md` tables | 17 | 17 |
| `.log` | 17 | 17 |
| `.json` | 6 | 6 |

Check: `for f in results/t1016/replay/t383*; do cmp $f results/t383/$(basename $f); done`

## Findings rows

| Row | Number | Logged | Replayed (ZL / IT2a) | Match |
|---|---|---|---|---|
| F398 | plume, next word z | 7.4 / 7.3 | 7.4 / 7.3 | yes |
| F398 | q after sh minus after ch | 11 points | +.115 / +.112 | yes |
| F398 | plume, nearby z, O/E | 5.1 / 5.9, +10% | 5.1 / 5.9, 1.10 / 1.09 | yes |
| F398 | loop, nearby z, O/E | 6.1 / 5.6, +10% | 6.1 / 5.6, 1.10 / 1.09 | yes |
| F398 | plume, first line z, O/E | 11.9 / 12.8, +17% | 11.9 / 12.8, 1.18 / 1.17 | yes |
| F398 | Latin plants z | 6 to 36 | 6.0 to 36.0 | yes |
| F398 | Voynich line-end plant z | 2.5 / 2.7 | 2.5 / 2.7 | yes |
| F398 | Latin/German pairs, next z | 1.5 to 12.8 | 1.5 to 12.8 | yes |
| F398 | Latin/German pairs, nearby z | 1 to 11 | 1.0 to 10.9 | yes |
| F399 | plume O/E long lines | .94 | .94 / .95 | yes |
| F399 | plume O/E last third | .85 | .85 / .85 | yes |
| F399 | plume O/E line-last | .70 | .70 / .70 | yes |
| F399 | long-line plant z | 14.5 to 18 | 18.0 / 14.5 | yes |
| F400 | random Latin z (first rule) | -5 | -4.8 / -5.2 | yes |
| F400 | hand max z | 3.9 | 3.9 / 3.8 | yes |
| F400 | loop O/E by section, hand 2 | .73 vs 1.14 | .73 vs 1.14 / same | yes |
| F400 | loop drift z | 7.3 / 7.4 | 7.3 / 7.4 | yes |
| F400 | shuffled marks z | .5 / -.7 | 0.5 / -0.7 | yes |
| F400 | hand-3 plant z | 16.1 / 18.4 | 16.1 / 18.4 | yes |
| F401 | 3x rare-mark plant | 1.7x, z 2.9 | 1.7, +2.9 (ZL) | yes |
| F401 | odd benched gallows in first lines | 71% | .71 (ZL) | yes |
| F401 | Latin m plant DiD z | 2.2 | 2.2 / 2.3 | yes |
| F401 | random marks z | 3.2 to 3.9 | 3.2 / 3.9 | yes |
| F401 | Voynich plant z | 1.1 to 1.5 | 1.1 / 1.5 | yes |
| F401 | plume DiD | +.006 / +.002 | +.0055 / +.0024 | yes |
| F401 | plume line 1 | +17% | 1.17 / 1.16 | yes (ZL) |
| F401 | plume words 1 and 2 | +5 to 7% | 1.05, 1.07 / 1.05, 1.07 | yes |
| F401 | plume last word | -13% | .87 / .87 | yes |

The hand tables in `t383[a-e].md` match the replayed tables, apart from the rounding notes below.

## Notes on the text (none changes a result)

- `t383c.md` has figures that no script writes. Recomputed with `t383_rare.words`: first-line share
  cph .61, cfh .66, ckh .10, cth .11 (match). `@175;` is line-last in 5 of its 6 words (match).
  Only 2 of those 5 follow a literal `aii`, which F691 already corrects.
- `t383a.md` says natural contrasts have juncM 6 to 13. Latin a/o is 5.9 / 5.7.
- F398 says natural pairs have first-line z of about 0. German s/t, left out of the `t383a.md` table,
  has 3.2 (ZL) and 0.7 (IT2a), still under the bar of 5.
- `t383e.md` says paragraph order has all |z| < 3. This holds for the Voynich rows; the random Latin
  control reaches +3.1 (ZL, P2).
