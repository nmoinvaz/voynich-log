# T1160 · Replay the committed T520 control and power experiments

Issue #763. Freeze before the timing step. Ledger worktree 7917f46a.
T520 scripts last changed in f9cf9b5b. Data checkout 816e49d8,
`$R/voynich_20261028/data/ZL3b-n.txt`, SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
No solver (last revision 73d38a1c). My T786 screen included F594's
herbal B population. This is a replay with the original scripts.

## Commands from the worktree root

Use CPython 3.14.7 and cached NumPy 2.5.5 offline. Run sequentially.
The local pilot times one random-page replicate including its null comparison
and prints only elapsed time. Append the projection before the replay.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
R=$HOME/Source/voynich-research
D=$HOME/Source/voynich-log/dl
O=results/t1160/replay
nice -n 10 mkdir -p "$O"
nice -n 10 uv run -q --offline --no-project --python 3.14 --with numpy==2.5.5 python -I -B -u scripts/t1160_pilot.py "$R" "$D/bible" "$O" "$D" "$O" > "$O/pilot.log"
nice -n 10 uv run -q --offline --no-project --python 3.14 --with numpy==2.5.5 python -I -B -u scripts/t520_line_hands.py "$R" "$D/bible" "$O" "$D" "$O" control > "$O/control_v2.log"
nice -n 10 uv run -q --offline --no-project --python 3.14 --with numpy==2.5.5 python -I -B -u scripts/t520_power.py "$R" "$D/bible" "$O" "$D" "$O" > "$O/power.log"
```

For the pilot use one replicate times 440 (three families, six rates and
twenty trials, then four power rates and twenty trials). Allow five minutes
extra for setup. If this exceeds one hour, stop before further output and
commit a smaller scope before any replay. Otherwise run the full commands
unchanged. Only control mode and the separate random-page power script are
allowed. Never call score or all, even if the control unexpectedly passes.
The power script never scores hand assignments.

## Tests and exclusions

Compare every scalar by path and compare bytes for control.json, control_v2.log,
power.json and power.log. Record all differences. Verify every F594 claim
against the applicable outputs, including control decisions and power counts.
Require exact decisive agreement and no hand-labeled outputs. Supported if
all decisive numbers match, refuted on any decisive mismatch, undecided if
a script cannot run. No changes to the primary F594 verdict.

Archive-only records are separate. The v1 program is absent from history.
Compare its shared rows and list the new or changed quantities separately,
including the changed final-glyph plant. Its timing is historical. No
committed spread emitter was found. Inventory spread.log and distinguish
original in-sample estimates from any checks derivable under the recorded
definitions. Neither the historical timing nor exploratory spread decides.
The final control and power tables decide. Record unexpected findings.

## Pilot and scope decision

The pilot exited 0. See [pilot.log](replay/pilot.log).

| Quantity | Seconds |
|---|---:|
| One replicate | 0.107615 |
| Projected total compute | 47.351 |
| Including setup allowance | 347.351 |

This is below one hour. Run the complete committed control and power commands above.
