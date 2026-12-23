# T1252: replay of T976 (#855)

**Supported.** T976 reproduces. `gate_summary.csv`, `gate.csv` and `verdict.txt` are byte-identical to `results/t976/`. The verdict is again control-failed, on the power gate. The manuscript's plants were not scored.

## Gate

| Gate | ZL3b old | ZL3b replay | IT2a old | IT2a replay | Needs | Pass |
|---|---|---|---|---|---|---|
| fit-mi | 1.0190 | 1.0190 | 1.0036 | 1.0036 | 1 +- .05 | both |
| fit-share | .0049 | .0049 | .0079 | .0079 | <= .01 | both |
| fit-sweeps | 1.0003 | 1.0003 | 1.0003 | 1.0003 | 1 +- .05 | both |
| false-alarm (of 20) | 1 | 1 | 1 | 1 | <= 2 | both |
| power-added (strength g) | .00702 (0.7) | .00702 (0.7) | .00802 (0.9) | .00802 (0.9) | >= .007 | both |
| power (of 20) | 6 | 6 | 9 | 9 | >= 16 | neither |

`gate.csv`: all 80 rows and 720 cells match (truth, reading, i, g, N, plant median, plant maximum, reach, flag).

## Other numbers

The first five rows are recomputed from `gate.csv`, old and replay alike.

| Number | ZL3b T976 README | ZL3b old / replay | IT2a T976 README | IT2a old / replay |
|---|---|---|---|---|
| Junction-only N, mean | .0142 | .0142 / .0142 | .0157 | .0157 / .0157 |
| Junction-only N, maximum | .0210 | .02095 / .02095 | .0243 | .02427 / .02427 |
| Junction-only N, sd | .0031 | .00315 / .00315 | .0040 | .00404 / .00404 |
| Class N above own plant median | .0069 | .0069 / .0069 | .0087 | .0087 / .0087 |
| Plant maximum above plant median | .0084 | .0084 / .0084 | .0087 | .00865 / .00865 |

| Number | T976 | Replay |
|---|---|---|
| Sampler check, total variation | .0073 | .0073 |
| Manuscript N, ZL3b and IT2a | .02484, .02525 | the gate's assert against `results/t951/explore.csv` passed |
| `verdict.txt` | control-failed | control-failed |

F1175's figures (power 6 and 9 of 20 against a bar of 16; fit, share, sweep and false-alarm gates pass) all reproduce.

## Not compared

- F1175's dh170 rerun figures (power 11 and 12 of 20, 5 of 12 rows changed). That was an x86 host and this replay ran on the macmini, as T976 did. `plan.md` excluded them before the run.
- `beside`. T976 never ran it.

## What this does and does not show

The numbers repeat on the same host and package versions. It does not change F1175's note that the plant draws differ on dh170.

## Commands

See `plan.md` for `$run`. One process at nice 10, about 18 min for the gate. No solver call, no patched script.

| Command | Exit |
|---|---|
| `$run ~/Source/voynich-log/dl results/t1252/replay gate` | 0 |
| `$run ~/Source/voynich-log/dl results/t1252/replay score` | 0 |
| `uv run ... python -I -B scripts/t1252_compare.py results/t976 results/t1252/replay` | 0 |

No replayed file is over 100 kB.
