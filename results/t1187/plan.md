# T1187 plan: replay T790

Committed before any replay run. Issue #790. Worktree at 243716fa, branch runs/i790-t1187, macmini (arm64), python 3.14.10. T790 ran on dh170 (x86).

## Commands, from the worktree root

```sh
scripts/t1187_run.sh
```

It copies `results/t790/plan.md` and `plan.sha256` into `results/t1187/replay/` (`score` refuses without them), then runs these, one process at a time, at `nice -n 10`, with `T="python3.14 -I -B scripts/t790_phrase.py ~/Source/voynich-log/dl/ivtff ~/Source/voynich-log/dl results/t1187/replay"`:

```sh
$T selftest
$T gate ZL3b
$T gate IT2a
$T control ZL3b
$T control IT2a
$T score
python3.14 -I -B scripts/t790_report.py results/t1187/replay
```

Old scripts run unchanged. No patched copy and no path fix. Seeds and constants are in `t790_phrase.py`: seed 790, 20 bases, plant rate .005, 15 strings.

## Time

One pooled null draw took 0.03 s and loading the control texts 0.2 s (load average 9). The replay has 480 null draws, so well under 1 minute. Full replay, no subset.

## Inputs

| File under `~/Source/voynich-log/dl` | sha256 |
|---|---|
| `ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `bible/Latin.xml` | `5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31` |
| `pliny/phi0978.phi001.perseus-lat2.xml` | `113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37` |

T790 recorded no input hashes. Later tasks (T813, T1009, T1031) recorded these same ones.

## What is compared

* `counts_*`, `gate_*`, `control_*`, `score.json`, `REPORT.md`, `logs/*`: byte for byte.
* `t790.svg`: byte for byte. Its footnote carries the host specs, so lines that differ only there are not decisive.
* Every number in `results/t790/REPORT.md` and the F884 row, including those typed into `t790_report.py` as text, which a byte compare cannot test.

All are decisive. No script imports `t156_161`, so there is no drift value and no hash-seed dependence expected. No script calls the solver. It was still built at task start: solver source 73d38a1c, `VOYNICH_APPROX` unset.
