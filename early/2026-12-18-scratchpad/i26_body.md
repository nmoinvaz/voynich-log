T382 tests the marginal phrases on the last page (f116v) as cribs: plaintext the scribe may also have enciphered in the main text. Each crib's letters, spaces dropped, are fitted to every run of glyphs inside a paragraph. The key is homophonic: one glyph stands for one letter, and a letter may have several glyphs. Up to E = 2 glyph positions may break their glyph's letter, to allow variant forms, slips and swapped neighbors. A fitting window's key then decodes the rest of the text, leaving out its own paragraph and its own trigram types, and is scored by mean letter-trigram log-probability (Latin and German). The real text's best window is compared with the best from each of 400 word-shuffled copies. Script `scripts/t382_f116v_cribs.py` at f37ee0a; the rule is in `tasks.csv` (T382) and in the script's docstring.

Cribs, from published readings: L0 `poxleber umen`, L1a `michiton oladabas multos`, L1b `anchiton oladabas multos`, L2 `six marix morix vix`, L3a `so nim geismich`, L3b `valsch vbren so nim gaf mich`.

**Earlier results that bear on this**
- Archive phase 17 (voynich-research `voynich_phase17`): `six marix morix vix` under simple and homophonic substitution found 15 forward and 22 reverse windows in ZL. Its exploratory glyph-shuffle null gave 2–10 windows, but that shuffle also destroys word shapes. It did not test whether a window's key reads other text.
- #13 (T363): religious cribs at section openings and ends, refuted (F371, F374).
- Local checks before this issue: the planted crib is the top-scoring window in both controls. Latin: plant −2.22, next −2.98. German: plant −2.363, next −2.388, a thin margin. A Voynich job takes about 12 s; a control job 80–120 s.

**Checkout and files**
- Your worktree `~/Source/voynich-log-i16`: `git fetch -q origin && git switch -c runs/i26-t382 origin/main` (main at 64cd64a or later). Write only `results/t382/` (`control.json`, `control.md`, `voynich.json`, `voynich.md`, `t382.md`, `control.log`, `voynich.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`.

**Budget:** 14 worker processes at `nice -n 10`.

**Commands** (macmini: `python3.14`)
```sh
W=~/Source/voynich-log-i16; D=~/Source/voynich-log/dl; R=$W/results/t382; mkdir -p $R
cd ~/Source/voynich-research
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $W/scripts/t382_f116v_cribs.py . $D/bible $W/scripts $D $R 14 control > $R/control.log 2>&1; echo \"control exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $W/scripts/t382_f116v_cribs.py . $D/bible $W/scripts $D $R 14 voynich > $R/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/done.txt"
nice -n 10 python3.14 -I -B $W/scripts/t382_f116v_cribs.py . $D/bible $W/scripts $D $R 1 report
```
Run the long line in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions**
- If `control.log` ends with `CONTROLS FAIL`, the voynich step refuses to run (assertion). Stop and post `control.md`; do not rerun.
- If a line in `done.txt` other than a control failure is not `exit 0`, stop and post the last 30 lines of that log.

**Acceptance (each can fail)**
- `done.txt` holds `control exit 0` and `voynich exit 0`.
- `control.json` has 101 runs for each of `Latin+`, `Latin-`, `German+`, `German-`; `voynich.json` has 401 for each of `ZL` and `IT`.
- `results/t382/t382.md` ends with a `Verdict:` line. If it reads `supported` or `control-failed`, say so first.

**Push:** commit `results/t382/` on `runs/i26-t382` as `Add T382 results`, push, and post a closing comment with `t382.md` pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** 55–70 min (404 control jobs, then 802 Voynich jobs, 14 workers).

**Depends on:** #13.

**Follow-on:** report to the coordinator and wait for the next task.
