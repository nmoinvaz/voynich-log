# T1000: replay of T389, plan

Written before any replay output was read.

## Commands

`scripts/t1000_run.sh`, one process at a time, `nice -n 10`, numpy via uv, `python -I -B`.
T389's scripts run unchanged, with their own seeds. Inputs: `~/Source/voynich-research` (816e49d8, as T389),
`~/Source/voynich-log/dl`.

```
t389_panel.py ~/Source/voynich-research DL/bible scripts DL OUT.jsonl STAGE all TEXTS
t389_explore.py ~/Source/voynich-research DL/bible scripts DL explore.jsonl
t389_report.py OUT stage1_a.jsonl stage1_b.jsonl stage2_a.jsonl stage2_b.jsonl
```

The exact text lists are in the script. Output goes to `results/t1000/replay/`.

Imported modules changed since T389's commit: `t347_design_sweep.py` only (opt-in switches).

## Time

T389's logged item times sum to 4,176 s (70 min), so the full replay exceeds 1 hour.
Timed step (items 1, 3, 7 on the Voynich): 20 s CPU, 108 s wall, load average 128 on 10 cores.
The same items took 9 s in T389. Wall time will depend on the load.

## Declared subset

Stage 1 drops the Italian, German, Hebrew and Greek Bibles (1,214 s logged). They repeat the Latin Bible's kind.
Everything else runs: 12 stage 1 texts, all 5 stage 2 texts, all items and the exploratory Dante check.
Logged time of the subset: about 50 min.

Out of scope: the four dropped rows. So the panel counts (x of 14 or 19) can only be checked with those rows
taken from T389's files, and will be marked as such.

## Comparison and verdict

Each replayed JSON row is compared with T389's row on every field but `secs`, then the tables and verdicts,
then each number in SUMMARY.md and findings F454, F455. Verdict by the issue's rule.

Time cap: 8 h wall.
