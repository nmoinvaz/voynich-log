T366: square table in Latin, Polish, Greek and Turkish with a split search

T362 (#12) refuted the square table in the 12 languages whose controls it read, but could not read Latin (9%), Polish (12%), Greek (9%) or Turkish (5%). A local smoke run read a Latin table at 86%, so this is search, not the model. Each solve now runs as 8 independent parts (4 restarts x 8M moves each) spread over the workers; the best part is kept. Script `scripts/t366_square_latin.py` at bd3d004; the rule is in `tasks.csv` (T366) and printed by the report.

**Earlier results that bear on this**
- #12 (T362, F372): 12/16 controls at 93–99%; Voynich decodes fit their language far worse than control decodes (−2.69 to −3.83 per letter vs −1.86 to −2.50). That is why this rule adds a fit bar.
- #13 (T363, F374): religious cribs under this table do not place or stand out.

**Checkout and files**
- `~/Source/voynich-log`, on a new branch `runs/i14-t366` from main. Write only `results/t366/` (`control.jsonl`, `voynich.jsonl`, `t366.md`, `control.log`, `voynich.log`, `done.txt`).
- `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`.

**Budget:** 16 worker processes at `nice -n 10`. If `uptime` shows a 1-minute load above 6 before you start (another project), use 12.

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-log && git switch main && git pull -q && git switch -c runs/i14-t366 && (cd solver && cargo build --release)
cd ~/Source/voynich-research
L=~/Source/voynich-log; R=$L/results/t366; mkdir -p $R; export VOYNICH_ANNEAL=$L/solver/target/release/anneal
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $L/scripts/t366_square_latin.py . $L/dl/bible $L/scripts $L/dl $R 16 control 8000000 4 8 > $R/control.log 2>&1; echo \"control exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $L/scripts/t366_square_latin.py . $L/dl/bible $L/scripts $L/dl $R 16 voynich 8000000 4 8 > $R/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/done.txt"
```
Run it in one background shell. On a crash, rerun the same command: finished parts are skipped. If no control reaches 60%, the voynich phase runs nothing and exits 0; that is expected. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that phase's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `control exit 0` and `voynich exit 0`.
- `control.jsonl` has 64 lines; real-order lines carry `acc`.
- `voynich.jsonl` has 32 lines per readable language.
- `t366.md` ends with a line containing `Verdict:`.

**Push:** commit `results/t366/` on `runs/i14-t366` as `Add T366 results`, push, post a closing comment with `t366.md` pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** about 3 min per part; controls 64 parts / 16 workers: about 13 min; Voynich up to 128 parts: about 26 min.

**Depends on:** #12.

**Follow-on:** report to the coordinator and wait for the next task.
