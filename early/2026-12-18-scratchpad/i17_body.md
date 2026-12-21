T372 gives Polish and Turkish the same chance Latin got in T370: three fresh square tables per language as controls; if at least 2 of 3 read at >= 60%, Voynich A and B are solved in that language with the same split search (8 parts x 4 restarts x 8M moves, best part kept) and judged by the share-plus-fit rule. Script `scripts/t370_square_latin_tables.py` at 3830fe4 with the language as its 12th argument (tables seeded `372-<language>-table-a/b/c`); the rule is in `tasks.csv` (T372) and printed by the report.

**Earlier results that bear on this**
- #15 (T370, F379): Latin fresh tables read 94% and 96% (one 4%, a search failure: its true key scores better); Voynich fits .70–.97 per letter worse than the controls (bar .30). Refuted.
- #14 (T366, F378): on T362's tables Polish read 12% and Turkish 9% even with the split search; Greek read 91% and the Voynich fit .63–.87 worse.
- #12 (T362, F372): 12 other languages refuted the same way.

**Checkout and files**
- `~/Source/voynich-log` (main checkout), on a new branch `runs/i17-t372` from main. Write only `results/t372/Polish/` and `results/t372/Turkish/` (`control.jsonl`, `voynich.jsonl`, `t372_<language>.md`, `control.log`, `voynich.log`, `done.txt`).
- `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Two other runners use worktrees `~/Source/voynich-log-i16` and `~/Source/voynich-log-i18`: do not touch them, and do not run `git worktree prune`.

**Budget:** 8 worker processes per language, both languages at once (16 in all) at `nice -n 10`. If `uptime` shows a 1-minute load above 4 before you start, use 6 per language.

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-log && git switch main && git pull -q && git switch -c runs/i17-t372 && (cd solver && cargo build --release)
cd ~/Source/voynich-research
L=~/Source/voynich-log; export VOYNICH_ANNEAL=$L/solver/target/release/anneal
for G in Polish Turkish; do R=$L/results/t372/$G; mkdir -p $R; caffeinate -is sh -c "nice -n 10 python3.14 -I -B $L/scripts/t370_square_latin_tables.py . $L/dl/bible $L/scripts $L/dl $R 8 control 8000000 4 8 $G > $R/control.log 2>&1; echo \"control exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $L/scripts/t370_square_latin_tables.py . $L/dl/bible $L/scripts $L/dl $R 8 voynich 8000000 4 8 $G > $R/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/done.txt" & done; wait
```
Run it in one background shell. On a crash, rerun that language's command: finished parts are skipped. If fewer than 2 tables read >= 60%, the voynich phase runs nothing and exits 0; that is expected. If your background watcher does not fire, check both `done.txt` files yourself.

**Stop conditions:** if a line in a `done.txt` is not `exit 0`, stop and post the last 30 lines of that phase's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- Each `done.txt` holds `control exit 0` and `voynich exit 0`.
- Each `control.jsonl` has 48 lines; real-order lines carry `acc`.
- Each `voynich.jsonl` has 32 lines if >= 2 tables are readable, else it is absent.
- Each `t372_<language>.md` has the header `T372: square table in <language>` and ends with a line containing `Verdict:`.

**Push:** commit `results/t372/` on `runs/i17-t372` as `Add T372 results`, push, post a closing comment with both `.md` files pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** about 5 min per part; per language 48 control parts / 8 workers about 30 min, Voynich 32 parts about 20 min; about 50 min in all.

**Depends on:** #15.

**Follow-on:** report to the coordinator and wait for the next task.
