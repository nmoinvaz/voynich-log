# T1059 plan: replay of T485

Written before any replay run.

## Commands

R = ~/Source/voynich-research, D = ~/Source/voynich-log/dl, S = a scratch folder outside the
repository. S/replay/t466 and S/replay/t484 are links to the committed results/t466 and results/t484,
which t485_inside.py reads (T466 texts for the v = 0 control, T484's fitted q).

PY = nice -n 10 uv run -q --no-project --with numpy python -I -B

1. PY scripts/t1059_run.py scripts/t485_inside.py R D/bible S/work D S/replay/t485
2. PY scripts/t1059_run.py scripts/t485_capacity.py R D/bible S/work D S/replay/t485
3. PY scripts/t1059_run.py scripts/t485_graph.py S/replay/t485

Seeds and grid are those written in the scripts (461; B seeds 1 to 5; q .5 and T484's q).
scripts/t1059_run.py runs the committed script unchanged and holds its pool to one worker.
No old script is copied or edited.

## Expected run time

Measured on small steps at load average about 130 (values not printed): setup 3 s, one grid job 7 s,
one B seed with the T448 measures 26 s wall (6 s CPU). The full run is 17 grid jobs, 20 B seeds and
2 A runs, about 12 minutes wall. Full replay, no subset. Time cap 45 minutes.

## What is compared

- t485.md, controls.md, capacity.md, t485.json and the six .lines.jsonl files, byte for byte.
- Every number in the F555 row of findings.csv against the replayed files.
- t485.svg is compared too but is not decisive: its footnote states the host and may change.
