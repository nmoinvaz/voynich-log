T370: square table in Latin judged on three fresh control tables

T366 (#14) could not read T362's Latin control table even with a split search (8%), but a local smoke run read another Latin table at 86%, so Latin is judged on three fresh tables. If at least 2 of 3 read at >= 60%, Voynich A and B are solved in Latin with the same split search (8 parts x 4 restarts x 8M moves, best part kept). Script `scripts/t370_square_latin_tables.py` at 4f4abfe; the rule is in `tasks.csv` (T370) and printed by the report.

**Earlier results that bear on this**
- #14 (T366): Latin 8%, Polish 12%, Turkish 9% unread; Greek read at 91%.
- #12 (T362, F372): 12/16 controls at 93–99%; Voynich decodes fit their language far worse than control decodes (−2.69 to −3.83 per letter vs −1.86 to −2.50). That is why this rule adds a fit bar.
- #13 (T363, F374): religious cribs under this table do not place or stand out.

**Checkout and files**
- `~/Source/voynich-log`, on a new branch `runs/i15-t370` from main. Write only `results/t370/` (`control.jsonl`, `voynich.jsonl`, `t370.md`, `control.log`, `voynich.log`, `done.txt`).
- `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`.

**Budget:** 16 worker processes at `nice -n 10`. If `uptime` shows a 1-minute load above 6 before you start (another project), use 12.

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-log && git switch main && git pull -q && git switch -c runs/i15-t370 && (cd solver && cargo build --release)
cd ~/Source/voynich-research
L=~/Source/voynich-log; R=$L/results/t370; mkdir -p $R; export VOYNICH_ANNEAL=$L/solver/target/release/anneal
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $L/scripts/t370_square_latin_tables.py . $L/dl/bible $L/scripts $L/dl $R 16 control 8000000 4 8 > $R/control.log 2>&1; echo \"control exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $L/scripts/t370_square_latin_tables.py . $L/dl/bible $L/scripts $L/dl $R 16 voynich 8000000 4 8 > $R/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/done.txt"
```
Run it in one background shell. On a crash, rerun the same command: finished parts are skipped. If no control reaches 60%, the voynich phase runs nothing and exits 0; that is expected. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that phase's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `control exit 0` and `voynich exit 0`.
- `control.jsonl` has 48 lines; real-order lines carry `acc`.
- `voynich.jsonl` has 32 lines if >= 2 tables are readable, else it is absent.
- `t370.md` ends with a line containing `Verdict:`.

**Push:** commit `results/t370/` on `runs/i15-t370` as `Add T370 results`, push, post a closing comment with `t370.md` pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** about 5 min per part under load; controls 48 parts / 16 workers: about 15 min; Voynich 32 parts: about 10 min.

**Depends on:** #14.

**Follow-on:** report to the coordinator and wait for the next task.
