T393 is an exploratory rerun of T382 (#26) under the Latin letter model alone. T382's German control failed: its plant was the best window at E 0 but fell just under the shuffled best at E 2 (−2.363 vs −2.346, p .040), so the script refused to score the Voynich (F406). The Latin control passed (−2.222 vs −2.822). This run drops the German model, reruns the Latin control under the Latin model only, and scores the Voynich only if that control passes. Its outcome is exploratory; T382's verdict stays control-failed. Script `scripts/t382_f116v_cribs.py` at 2dbbd76 (new optional LANGS argument); rule in `tasks.csv` (T393).

**Earlier results that bear on this**
- #26 (T382): controls as above; long cribs L1a, L1b, L3b have 0 windows at E 0 and 1–53 at E 2 in the control texts, so they carry little power.
- #13 (T363): religious cribs at section openings and ends, refuted (F371, F374).

**Checkout and files**
- Your worktree `~/Source/voynich-log-i16`: `git fetch -q origin && git switch -c runs/i33-t393 origin/main` (main at 2dbbd76 or later). Write only `results/t393/` (`control.json`, `control.md`, `voynich.json`, `voynich.md`, `t382.md`, `control.log`, `voynich.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`.

**Budget:** 14 worker processes at `nice -n 10`.

**Commands** (macmini: `python3.14`; the `-` keeps the default shuffle count)
```sh
W=~/Source/voynich-log-i16; D=~/Source/voynich-log/dl; R=$W/results/t393; mkdir -p $R
cd ~/Source/voynich-research
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $W/scripts/t382_f116v_cribs.py . $D/bible $W/scripts $D $R 14 control - Latin > $R/control.log 2>&1; echo \"control exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $W/scripts/t382_f116v_cribs.py . $D/bible $W/scripts $D $R 14 voynich - Latin > $R/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/done.txt"
nice -n 10 python3.14 -I -B $W/scripts/t382_f116v_cribs.py . $D/bible $W/scripts $D $R 1 report - Latin
```
Run the long line in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions**
- If `control.log` ends with `CONTROLS FAIL`, the voynich step refuses to run (assertion). Stop and post `control.md`; do not rerun.
- If a line in `done.txt` other than a control failure is not `exit 0`, stop and post the last 30 lines of that log.

**Acceptance (each can fail)**
- `done.txt` holds `control exit 0` and `voynich exit 0`.
- `control.json` has exactly two arms, `Latin+` and `Latin-`, with 101 runs each; `voynich.json` has 401 for each of `ZL` and `IT`.
- `results/t393/t382.md` ends with a `Verdict:` line. If it reads `supported` or `control-failed`, say so first.

**Push:** commit `results/t393/` on `runs/i33-t393` as `Add T393 results`, push, and post a closing comment with `t382.md` pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** 40–90 min (202 control jobs, then 802 Voynich jobs, 14 workers).

**Depends on:** #26.

**Follow-on:** report to the coordinator and wait for the next task.
