# T1240 plan: replay of T812 (issue #843)

Written before the replay. Base commit 007de25e, coordinator Mac, one process, nice -n 10.

## Commands

`scripts/t1240_run.sh`, which runs:

- `t812_far.py ~/Source/voynich-log/dl/ivtff ~/Source/voynich-log/dl ~/Source/voynich-log/dl/timm_gen results/t1240/replay gate R L base`
  for R in ZL3b, IT2a and L in A, B. Seed 812, 200 shuffle and 200 Euler bases, 20 plants (script defaults). The gate phase reads no Timm file.
- `t1240_extra.py` with seed 8120 and 20 bases: page and token counts, and the README's pilot values. The pilot's code was not committed.
- `t1240_t812_report.py`: `t812_report.py` with only its hard-coded folder changed to `results/t1240/replay`.

No old script is changed. No solver and no t156_161 import, so no hash-seed drift. The score phase was never run and is not run here.

## Run time

One ZL3b step timed (no values printed): stats 0.05 s (A) and 0.42 s (B), Euler redraw under 0.1 s. Expected total under 20 minutes. Full replay, no subset.

## What decides

- Decisive: the four gate_*_base.json files, the log lines, tables.md, and the numbers in F899 and results/t812/README.md that come from them or from plain counts.
- Not decisive: the README's pilot values (observed D, shuffle band, Euler range, paired-plant dG), since no pilot script is committed. Values that do not depend on a random draw
  (observed D, full D_all) are expected to match. t812.svg's footnote holds host details, so a byte difference there is not decisive.
