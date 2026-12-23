# T1199: does T901 reproduce on a replay of its own scripts?

**Supported.** The replayed gate and score files are byte-identical to T901's. All 70 numbers
compared below match. The replay was full, with no subset.

The one file that is not byte-identical is the figure `t901.svg`. It differs on line 62 only, the
footnote naming the machine that drew it: `Apple M5 Pro, 48 GB, macOS 27.2.1` in the original,
`Apple M5, 32 GB, macOS 27.0.1` here.

## Files

| File | results/t901 against results/t1199/replay | sha256 of the replay (first 16) |
|---|---|---|
| gate.json | byte-identical | 41e5ff366cd2dcb7 |
| score.json | byte-identical | 97ecd140a5170c62 |
| t901.svg | line 62 differs (machine footnote) | 4417e77473286137 |

The score run without -I, written to a scratch folder, is also byte-identical to the original
score.json, and its log equals the isolated run's log. No replayed file is over 100 kB.

## Commands

Run from the worktree root on base 351c24b8, one process at `nice -n 10`.

| Step | Command | Exit | Seconds |
|---|---|---:|---:|
| gate | `scripts/t901_run.sh gate results/t1199/replay` | 0 | 2180 |
| score | `scripts/t901_run.sh score results/t1199/replay` | 0 | 82 |
| figure | `nice -n 10 uv run -q --no-project --python python3.14 python -I -B scripts/t1199_t901_graph.py` | 0 | under 1 |
| score without -I, first try | `T901_PY_FLAGS= scripts/t901_run.sh score <scratch>` | 1 | under 1 |
| score without -I, rerun | the same, after copying the replayed gate.json into the scratch folder | 0 | 81 |
| comparison | `nice -n 10 uv run -q --no-project --python python3.14 python -I -B scripts/t1199_compare.py` | 0 | under 1 |

The first try without -I stopped with `check failed: gate.json is missing`. The score step reads
the gate from its output folder, and the plan's command pointed it at an empty one. This was a
fault in the replay's command, not in T901's scripts.

## Scripts added

- `scripts/t1199_t901_graph.py`: `t901_graph.py` with two paths changed by sed, so it reads the
  replayed JSON and writes the figure under results/t1199/replay/.
- `scripts/t1199_compare.py`: prints the table below.

No old script was changed. No wrapper for a worker pool was needed.

## Not replayed

- The pilot counts in T901's Limits (60/40 order found in 8 to 11 of 100 sets, edge-only read as a
  word order in 4 to 7 of 100). No pilot script is committed.
- The gate without -I. T901 says both steps rerun byte for byte with and without -I. Only the score
  was checked without it.

## Compared numbers

"Logged" is the text of results/t901/README.md or row F1015. "Replayed" is computed from the
replayed JSON with two more digits.

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| pairs touching twice or more (README, F1015), ZL | 1887 | 1887.00 | yes |
| pairs touching twice or more (README, F1015), IT2a | 1789 | 1789.00 | yes |
| adjacencies, ZL | 6091 | 6091.00 | yes |
| adjacencies, IT2a | 5705 | 5705.00 | yes |
| S (README, F1015), ZL | .042 | 0.04233 | yes |
| S (README, F1015), IT2a | .037 | 0.03733 | yes |
| S over exchanged copies (README, F1015), ZL | .026 | 0.02589 | yes |
| S over exchanged copies (README, F1015), IT2a | .022 | 0.02198 | yes |
| S minus that (README, F1015), ZL | .016 | 0.01644 | yes |
| S minus that (README, F1015), IT2a | .015 | 0.01535 | yes |
| adjacent p (README, F1015), ZL | .001 | 0.00100 | yes |
| adjacent p (README, F1015), IT2a | .012 | 0.01200 | yes |
| placebo p (README, F1015), ZL | .75 | 0.7500 | yes |
| placebo p (README, F1015), IT2a | .31 | 0.3140 | yes |
| IT2a copies at or above the real value (of 999) | 11 | 11.00 | yes |
| copies allowed by p <= .01 | 9 | 9.00 | yes |
| share of T881's excess kept (%), manuscript, ZL | 38 | 37.68 | yes |
| share of T881's excess kept (%), manuscript, IT2a | 41 | 41.32 | yes |
| share of T881's excess kept (%), Latin, ZL | 107 | 107.27 | yes |
| share of T881's excess kept (%), Latin, IT2a | 111 | 111.26 | yes |
| share of T881's excess kept (%), Naibbe, ZL | 98 | 97.64 | yes |
| share of T881's excess kept (%), Naibbe, IT2a | 100 | 100.39 | yes |
| share kept (%), planted 70/30, ZL | 97 | 96.68 | yes |
| share kept (%), planted edge-only, ZL | -1 | -0.97 | yes |
| share kept (%), planted 70/30, IT2a | 99 | 99.33 | yes |
| share kept (%), planted edge-only, IT2a | 8 | 8.37 | yes |
| F1015 'about 40%' remains, mean of ZL and IT2a (%) | 40 | 39.50 | yes |
| gate found of 40, shuffled edges, ZL | 0 | 0.00 | yes |
| gate found of 40, shuffled edges, IT2a | 0 | 0.00 | yes |
| gate found of 40, word edges, ZL | 36 | 36.00 | yes |
| gate found of 40, word edges, IT2a | 38 | 38.00 | yes |
| gate found of 40, common edges, ZL | 38 | 38.00 | yes |
| gate found of 40, common edges, IT2a | 37 | 37.00 | yes |
| gate found of 40, edge edges, ZL | 0 | 0.00 | yes |
| gate found of 40, edge edges, IT2a | 2 | 2.00 | yes |
| gate found of 40, edge one_glyph, ZL | 40 | 40.00 | yes |
| gate found of 40, edge one_glyph, IT2a | 40 | 40.00 | yes |
| fixture Latin adjacent p, ZL | .001 | 0.00100 | yes |
| fixture Latin placebo p, ZL | .073 | 0.07300 | yes |
| fixture Latin adjacent p, IT2a | .001 | 0.00100 | yes |
| fixture Latin placebo p, IT2a | .71 | 0.7090 | yes |
| fixture Naibbe adjacent p, ZL | .001 | 0.00100 | yes |
| fixture Naibbe placebo p, ZL | .43 | 0.4280 | yes |
| fixture Naibbe adjacent p, IT2a | .001 | 0.00100 | yes |
| fixture Naibbe placebo p, IT2a | .77 | 0.7680 | yes |
| Currier A, S minus copies, ZL | .016 | 0.01553 | yes |
| Currier A, p, ZL | .14 | 0.1360 | yes |
| Currier A, S minus copies, IT2a | .031 | 0.03105 | yes |
| Currier A, p, IT2a | .082 | 0.08200 | yes |
| Currier B, S minus copies, ZL | .017 | 0.01697 | yes |
| Currier B, p, ZL | .006 | 0.00600 | yes |
| Currier B, S minus copies, IT2a | .014 | 0.01353 | yes |
| Currier B, p, IT2a | .025 | 0.02500 | yes |
| one edit apart, S minus copies, ZL | .029 | 0.02932 | yes |
| one edit apart, p, ZL | .035 | 0.03500 | yes |
| one edit apart, S minus copies, IT2a | .011 | 0.01103 | yes |
| one edit apart, p, IT2a | .15 | 0.1510 | yes |
| other than one edit, S minus copies, ZL | .014 | 0.01433 | yes |
| other than one edit, p, ZL | .007 | 0.00700 | yes |
| other than one edit, S minus copies, IT2a | .016 | 0.01554 | yes |
| other than one edit, p, IT2a | .017 | 0.01700 | yes |
| both among 50 commonest, S minus copies, ZL | .014 | 0.01378 | yes |
| both among 50 commonest, p, ZL | .013 | 0.01300 | yes |
| both among 50 commonest, S minus copies, IT2a | .013 | 0.01270 | yes |
| both among 50 commonest, p, IT2a | .029 | 0.02900 | yes |
| other than 50 commonest, S minus copies, ZL | .026 | 0.02564 | yes |
| other than 50 commonest, p, ZL | .032 | 0.03200 | yes |
| other than 50 commonest, S minus copies, IT2a | .024 | 0.02360 | yes |
| other than 50 commonest, p, IT2a | .066 | 0.06600 | yes |
| verdict; gate | undecided; passed | undecided; passed | yes |
