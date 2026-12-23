# T1180 · Replay of T754

**Verdict: supported.** Every decisive number of T754 and F850 reproduces. `tables.md`, `verdict.json`, `gate.md`,
all four gate JSON files and both score JSON files are byte-identical. The call is again **mixed**.

Issue #783. Plan: `plan.md`. Full replay, no subset. Replayed files: `replay/`, with hashes in `replay/texts.sha256`.

## Compared numbers

Logged values are from `results/t754/README.md` and F850 (`findings.csv:851`).

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Call | mixed | mixed | yes |
| Gate, ZL mi_z / same_z within 1 SE | 20/20, 20/20 | 20/20, 20/20 | yes |
| Gate, GC2a mi_z / same_z within 1 SE | 19/20, 20/20 | 19/20, 20/20 | yes |
| ZL mi_z as read, joined, change | +67.77, +53.61, -14.16 | +67.770, +53.613, -14.157 | yes |
| ZL mi_z paired SE, change/SE | 18.40, -0.77 | 18.400, -0.77 | yes |
| ZL same_z as read, joined, change | -6.77, -4.23, +2.54 | -6.773, -4.234, +2.540 | yes |
| ZL same_z paired SE, change/SE | 1.43, +1.78 | 1.426, +1.78 | yes |
| GC2a mi_z as read, joined, change | +81.93, +60.38, -21.55 | +81.929, +60.375, -21.554 | yes |
| GC2a mi_z paired SE, change/SE | 17.17, -1.26 | 17.167, -1.26 | yes |
| GC2a same_z as read, joined, change | -8.91, -5.83, +3.08 | -8.911, -5.829, +3.082 | yes |
| GC2a same_z paired SE, change/SE | 1.77, +1.74 | 1.768, +1.74 | yes |
| Change in paired SE, range | 0.8 to 1.8 | 0.77 to 1.78 | yes |
| Random joins, ZL mi_z mean change, mean SE | -9.51, 16.56 | -9.514, 16.557 | yes |
| Random joins, ZL same_z mean change, mean SE | +1.06, 1.60 | +1.058, 1.603 | yes |
| Random joins, GC2a mi_z mean change, mean SE | -11.87, 16.97 | -11.868, 16.971 | yes |
| Random joins, GC2a same_z mean change, mean SE | +1.39, 2.02 | +1.385, 2.016 | yes |
| Same-glyph O/E as read, range | 0.73 to 0.80 | 0.72 to 0.80 | **no** (text slip) |
| Same-glyph O/E joined, range | 0.79 to 0.92 | 0.79 to 0.92 | yes |
| Random change as share of real change | half to two thirds | 0.42 to 0.67 | **no** (text slip) |
| GC2a doubtful spaces joined, A and B | 606, 1610 | 606, 1610 | yes |
| Repro equality checks | 11 of 11 | 11 of 11 | yes |

## Text slips

Neither changes the call.

1. `results/t754/README.md:27` says same-glyph observed over expected rises from "0.73–0.80" as read.
   `results/t754/tables.md:33` and `:34` give GC2a 0.7243 (A) and 0.7279 (B). The range is 0.72 to 0.80.
2. F850 (`findings.csv:851`) says random joins move item 2 "by half to two thirds as much". The ratios of
   `results/t754/README.md:20`-`23` (random mean change over real change) are 0.67 (ZL mi_z), 0.42 (ZL same_z),
   0.55 (GC2a mi_z) and 0.45 (GC2a same_z). Two of the four are under half.

## Files

| Old file | Result |
|---|---|
| done.gate_GC2a.txt | not byte-identical: clock times and chunk in name; exit codes ['0', '0'] then, ['0', '0'] now |
| done.gate_ZL.txt | not byte-identical: clock times and chunk in name; exit codes ['0', '0'] then, ['0', '0'] now |
| done.score_GC2a.txt | not byte-identical: clock time; exit 0 then, 0 now |
| done.score_ZL.txt | not byte-identical: clock time; exit 0 then, 0 now |
| fixture.log | byte-identical |
| fixture_--mutate=count.log | not byte-identical: script directory and one traceback line number (284 then, 286 now) |
| fixture_--mutate=drawing.log | not byte-identical: script directory and one traceback line number (284 then, 286 now) |
| fixture_--mutate=edge.log | not byte-identical: script directory and one traceback line number (284 then, 286 now) |
| fixture_--mutate=shrink.log | not byte-identical: script directory and one traceback line number (284 then, 286 now) |
| gate.md | byte-identical |
| gate_GC2a.log | not byte-identical: one old log, two new; 1/1 readable old records equal a row of the 20 in the replayed JSON |
| gate_GC2a_0.json | byte-identical |
| gate_GC2a_1.json | byte-identical |
| gate_ZL.log | not byte-identical: one old log, two new; 2/2 readable old records equal a row of the 20 in the replayed JSON |
| gate_ZL_0.json | byte-identical |
| gate_ZL_1.json | byte-identical |
| gate_report.log | byte-identical |
| report.log | byte-identical |
| repro.json | byte-identical |
| repro.log | byte-identical |
| score_GC2a.json | byte-identical |
| score_GC2a.log | byte-identical |
| score_ZL.json | byte-identical |
| score_ZL.log | byte-identical |
| t754.svg | not byte-identical: host in the footnote line only |
| tables.md | byte-identical |
| verdict.json | byte-identical |

The old `plan.md` and `README.md` are prose and are not replayed.

What differs, and why:

* `done.*.txt`: clock times. The committed run script names gate done files and logs by chunk. The old folder has one per reading.
* `gate_ZL.log`, `gate_GC2a.log`: each old log is one damaged line. Both chunks wrote to the same file, because the script
  that ran the gate left the chunk out of the name (fixed in b4822466). The readable records agree with the replayed JSON.
* Fixture mutation logs: the tracebacks name line 284 for the `fixture(MUTATE)` call, and the committed `t754_join.py`
  has it at line 286. The script is the same from 2fcca2cc to now, so the old logs came from a draft two lines shorter.
  The failing checks and messages are the same.
* `t754.svg`: the host line. The old run was on an Apple M5 Pro (48 GB, macOS 27.2.1), the replay on an Apple M5 (32 GB, 27.0.1).

## Commands

Scripts are unchanged. `scripts/t1180_t754_run.sh` and `scripts/t1180_t754_graph.py` are sed copies with the output
folder moved (the run script also reads scripts from this worktree). `scripts/t1180_compare.py` writes the tables above.
Data: `~/Source/voynich-log/dl` and `~/Source/voynich-research` at 816e49d8.

| Command (`r=scripts/t1180_t754_run.sh`) | Exit |
|---|---|
| `$r fixture` | 0 |
| `$r fixture --mutate=drawing`, `count`, `edge`, `shrink` | 1 each, as intended |
| `$r repro` | 0 |
| `$r gate ZL 0`, `ZL 1`, `GC2a 0`, `GC2a 1` | 0 each |
| `$r gate_report` | 0 |
| `$r score ZL`, `$r score GC2a` | 0 each |
| `$r report` | 0 |
| `python -P -s -B scripts/t1180_t754_graph.py` | 0 |
| `python -I -B scripts/t1180_compare.py` | 0 |

## Deviations

* The replay took about 2 h 10 min, not the 15 min in the plan. The first gate output had been seen when this was clear,
  so no subset was chosen and the full replay ran.
* The 50 min cap on the sequencing shell fired during `gate ZL 1`. The script meant to run the remaining phases did not
  see the still-running chunk and started a second `gate ZL 1` beside it for about 4 minutes. The second copy was stopped.
  It had truncated the shared log, so `replay/gate_ZL_1.log` holds NUL bytes and only the last copies. The first run
  finished with exit 0, and its `gate_ZL_1.json` is byte-identical to the original. The chunk was not rerun for the log.
